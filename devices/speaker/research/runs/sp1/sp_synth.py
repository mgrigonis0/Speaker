"""sp1 stage E: text -> an average man's / woman's speech (the trained networks + WORLD).
    python3 -I sp_synth.py OUT_PREFIX ["text"] [GV=1]   -> OUT_PREFIX_man.wav, OUT_PREFIX_woman.wav
GV (global variance, Toda & Tokuda 2007): a network trained on squared error predicts the mean of what speakers do, so
its tracks are flatter than any real one (the muffled, buzzy "average voice"). The postfilter scales each track's
movement around its utterance mean to the real speakers' typical spread (per sex, measured on the training set)."""
import os, sys, re, json, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, HERE); sys.path.insert(0, PROTO)
import torch, pyworld as pw
from scipy.io import wavfile
import sp_train as TR, sp_data as SD, sp_prep as PP
import lyrics as LY
TEXT = ('Joy measured the thick beige rug with a yellow ruler, then she pushed it toward the window. '
        'Could you bring the cheap vase, or should I wait in the garage? Pat\'s fresh hot soup was nearly finished by noon.')
FS = 24000; FFT = pw.get_cheaptrick_fft_size(FS)


def gv_stats(sex):
    f = '/home/claude/data/sp/gv_%s.npy' % sex
    if os.path.exists(f): return np.load(f)
    V = [u['y'].var(0) for u, s in ((u, TR.D['sex'][u['spk']]) for u in TR.D['U']) if s == sex]
    g = np.median(np.array(V), 0); np.save(f, g); return g


def plan(text):
    wd = PP.words_of(text); seg = []
    for wi, (w, pu) in enumerate(wd):
        pr = LY.pron(w)
        for j, p in enumerate(pr):
            st = int(p[-1]) if p[-1].isdigit() else -1
            seg.append(dict(p=re.sub(r'\d', '', p), stress=st, w=wi, wpos=j, wlen=len(pr), punct=pu if j == len(pr) - 1 else ''))
        if pu and wi < len(wd) - 1: seg.append(dict(p='pau', stress=-1, w=wi, wpos=-1, wlen=0, punct=pu))
    for i, q in enumerate(seg): q['s'] = 0.2 + 0.1 * i; q['e'] = q['s'] + 0.1      # placeholder times: only the order matters here
    return wd, seg


def points(sex):
    P = pickle.load(open('/home/claude/data/sp/points.pkl', 'rb'))[sex]
    return {k: float(np.nanmedian(v)) for k, v in P.items()}


def synth(text, sex, gv=True, rate=1.0, calib=True):
    dm = TR.Dur(); dm.load_state_dict(torch.load('/home/claude/data/sp/dur.pt')); dm.eval()
    am = TR.Ac(); am.load_state_dict(torch.load(os.environ.get('SP_AC', '/home/claude/data/sp/ac.pt'))); am.eval()
    ids = [i for i, s in enumerate(TR.D['sex']) if s == sex]
    wd, seg = plan(text); n0 = int(round((seg[-1]['e'] + 0.3) / SD.FP))
    tab = SD.phone_table(seg, wd, n0); ctx = torch.tensor(SD.ctx_ids(tab))[None]; pf = torch.tensor(np.stack([t[1] for t in tab]))[None]
    with torch.no_grad():
        ed = dm.inp.se.weight[ids].mean(0, keepdim=True); ea = am.inp.se.weight[ids].mean(0, keepdim=True)
        ld = dm(ctx, pf, ed)[0].numpy()
    d = np.exp(ld)
    if calib:       # point 6: the real speakers' rate (phones per second, pauses out); the model's mean-voice rate drifts
        P = points(sex); sp_ = [i for i, t in enumerate(tab) if TR.D['PH'][t[0]] not in ('sil', 'pau')]
        rate = rate * (P['rate'] / (len(sp_) / (d[sp_].sum() * SD.FP)))
    if calib and os.environ.get('SP_FLEN', '1') == '1':
        # point 6: vowels of a phrase's last word, lengthened x1.32 / 1.33 re the same vowel elsewhere in real speech;
        # the model gave x1.6-1.7 (sp1 run 2): scaled to the real ratio
        VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split()); pfa = np.stack([t[1] for t in tab])
        fin = [i for i, t in enumerate(tab) if TR.D['PH'][t[0]] in VOW and pfa[i, 7] == 0 and pfa[i, 8:11].any()]
        oth = [i for i, t in enumerate(tab) if TR.D['PH'][t[0]] in VOW and pfa[i, 7] > 0]
        rs = [d[i] / np.median([d[j] for j in oth if tab[j][0] == tab[i][0]]) for i in fin if any(tab[j][0] == tab[i][0] for j in oth)]
        if rs:
            ratio = float(np.median(rs))
            if ratio > P['flen']: d[fin] *= P['flen'] / ratio
    dur = np.maximum(1, np.round(d / rate)).astype(int); dur[0] = int(0.15 / SD.FP); dur[-1] = int(0.3 / SD.FP)
    tab2, a = [], 0
    for (p, f, _, _), L in zip(tab, dur): tab2.append((p, f, a, a + L)); a += L
    idx, pos = SD.frames(tab2)
    with torch.no_grad():
        out = am(ctx, pf, torch.tensor(idx)[None], torch.tensor(pos)[None], ea)[0]
    y = (out * TR.SD + TR.MU).numpy().astype(np.float64); voiced = torch.sigmoid(out[:, 61]).numpy() > 0.5
    if gv:
        g = gv_stats(sex)
        for k in range(1, 60):                                      # not the energy term (0); f0 by its own points below
            m = y[:, k].mean(); s = y[:, k].std() + 1e-9
            y[:, k] = m + (y[:, k] - m) * min(3.0, np.sqrt(g[k]) / s)
    if calib and os.environ.get('SP_MOVE', '1') == '1':
        # point 10: inside vowels the real envelope keeps moving (0.05 / 0.07 per 5 ms, men / women); the network's
        # stands still (0.02): the fast part of each track (around its own 25 ms mean) is scaled up to the real movement
        P = points(sex); VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
        vf = np.isin(idx, [i for i, t in enumerate(tab) if TR.D['PH'][t[0]] in VOW])
        def mv(z): return float(np.median(np.abs(np.diff(z[:, 1:60], axis=0)).mean(1)[vf[1:] & vf[:-1]]))
        sm = np.stack([np.convolve(y[:, k], np.ones(5) / 5, 'same') for k in range(60)], 1)
        k_ = min(4.0, max(1.0, P['mv_in'] / max(mv(y), 1e-6)))
        # only inside phones (2 frames clear of each join): the joins already move as much as real ones (point 10)
        inner = np.zeros(len(y), bool)
        for (_, _, a0, b0) in tab2: inner[a0 + 2:b0 - 2] = True
        w_ = np.convolve(inner.astype(float), np.ones(3) / 3, 'same')[:, None]
        y[:, 1:60] = y[:, 1:60] + w_ * (k_ - 1) * (y[:, 1:60] - sm[:, 1:60])
    if os.environ.get('SP_F0SMOOTH', '1') == '1':
        # point 5: the network's frame-wise f0 wobbles 43 cents around its own 50 ms smooth, real speech 13 (sp1 run 2):
        # frame noise, not voice. Smoothed over 35 ms (median, then mean)
        from scipy.ndimage import median_filter
        y[:, 60] = np.convolve(median_filter(y[:, 60], 5, mode='nearest'), np.ones(7) / 7, 'same')
    if calib:       # point 1: the real speakers' pitch level and range (5-95 %, semitones) of voiced frames
        P = points(sex); lv = y[voiced, 60]; m = np.median(lv)
        r = 12 * np.log2(np.exp(np.percentile(lv, 95) - np.percentile(lv, 5)))
        y[:, 60] = m + (y[:, 60] - m) * (P['range'] / max(r, 1e-3))
        y[:, 60] += np.log(2 ** (P['level'] / 12)) - m
    if calib and os.environ.get('SP_ACC', '1') == '1':
        # point 4: stressed vowels sit +1.0 / +0.7 st over the phrase's line in real speech; ours about +2.7: the f0's
        # movement around each phrase's line is scaled down to the real accent size (the line, i.e. declination, kept)
        import sp_analyse as AN
        u_ = dict(y=y.astype(np.float32), idx=idx, ctx=SD.ctx_ids(tab), pf=np.stack([t[1] for t in tab]), dur=dur.astype(np.float32))
        u_['y'][:, 61] = voiced; R = AN.per_utt(u_)
        acc = (np.median(R['acc_s']) - np.median(R['acc_u'])) if R['acc_s'] and R['acc_u'] else 0
        if acc > P['acc']:
            # only the slow part of the movement (around a 50 ms smooth) is scaled: the micro-wobble (point 5) stays.
            # The real range (13.5 / 13.2 st) with small accents comes from the phrases' own levels moving (resets,
            # steps): the phrase lines are spread around the utterance's median until the range is the real one
            a = P['acc'] / acc; phr = u_['pf'][:, 11]; t = np.arange(len(y)) * SD.FP; L = y[:, 60].copy(); m0 = np.median(y[voiced, 60])
            segs = []
            for p_ in np.unique(phr):
                fr = np.isin(idx, np.where(phr == p_)[0])
                if (fr & voiced).sum() > 20:
                    c = np.polyfit(t[fr & voiced], y[fr & voiced, 60], 1); L[fr] = np.polyval(c, t[fr])
                    tm = t[fr & voiced].mean(); segs.append((fr, c[0], np.polyval(c, tm), tm))
            r = y[:, 60] - L; rs = np.convolve(r, np.ones(10) / 10, 'same'); rm = r - rs
            # point 2: each phrase's slope scaled so the median slope is the real declination (st / s -> log units)
            sl = np.median([c_ for _, c_, _, _ in segs]) if segs else 0; kd = (P['dec'] * np.log(2) / 12) / sl if sl < 0 else 1.0
            def build(b):
                L2 = L.copy()
                for fr, c_, mid, tm in segs: L2[fr] = m0 + b * (mid - m0) + kd * c_ * (t[fr] - tm)
                return L2 + a * rs + rm
            def rng(z): return 12 * np.log2(np.exp(np.percentile(z[voiced], 95) - np.percentile(z[voiced], 5)))
            bs = np.linspace(1, 4, 61); b = bs[int(np.argmin([abs(rng(build(b_)) - P['range']) for b_ in bs]))]
            y[:, 60] = build(b); y[:, 60] += np.log(2 ** (P['level'] / 12)) - np.median(y[voiced, 60])
    f0 = np.where(voiced, np.exp(y[:, 60]), 0.0)
    sp = pw.decode_spectral_envelope(np.ascontiguousarray(y[:, :60]), FS, FFT)
    if calib and os.environ.get('SP_TILT', '1') == '1':
        # point 9: vowels' 2-4 kHz vs 0.5-1 kHz; a ramp in dB per octave above 700 Hz makes ours match the real median
        P = points(sex); FR = np.fft.rfftfreq(FFT, 1 / FS); VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
        vf = np.isin(idx, [i for i, t in enumerate(tab) if TR.D['PH'][t[0]] in VOW])
        S = 10 * np.log10(sp[vf] + 1e-12).mean(0); t_ = S[(FR >= 2000) & (FR < 4000)].mean() - S[(FR >= 500) & (FR < 1000)].mean()
        oct_ = np.log2(np.maximum(FR, 700) / 700); span = np.log2(2800 / 700) - np.log2(max(707, 700) / 700)
        g = (P['tilt'] - t_) / span; sp = sp * 10 ** (g * oct_ / 10)[None, :]
        y[:, :60] = pw.code_spectral_envelope(sp, FS, 60)
    ap = pw.decode_aperiodicity(np.ascontiguousarray(np.clip(y[:, 62:], -60, 0)), FS, FFT)
    w = pw.synthesize(f0, sp, ap, FS, SD.FP * 1000)
    yy = y.astype(np.float32).copy(); yy[:, 61] = voiced
    u = dict(y=yy, idx=idx, ctx=SD.ctx_ids(tab), pf=np.stack([t[1] for t in tab]), dur=dur.astype(np.float32))
    return w / (np.abs(w).max() + 1e-9) * 0.8, dict(dur=dur.tolist(), phones=[TR.D['PH'][t[0]] for t in tab], f0=f0, u=u)


if __name__ == '__main__':
    pre = sys.argv[1]; text = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else TEXT; gv = (sys.argv[3] if len(sys.argv) > 3 else '1') == '1'
    calib = (sys.argv[4] if len(sys.argv) > 4 else '1') == '1'
    for sex, name in (('male', 'man'), ('female', 'woman')):
        w, info = synth(text, sex, gv, calib=calib)
        wavfile.write('%s_%s.wav' % (pre, name), FS, (w * 32767).astype(np.int16))
        f0 = info['f0']; print(name, 'length %.1f s, median f0 %.0f Hz' % (len(w) / FS, np.median(f0[f0 > 0])), flush=True)
        import sp_analyse as AN
        R = AN.per_utt(info['u']); P = points(sex)
        def m(x): return float(np.median(x)) if len(x) else float('nan')
        ours = dict(level=R.get('level'), range=R.get('range'), dec=m(R['dec']), acc=m(R['acc_s']) - m(R['acc_u']), wob=m(R['wob']), rate=R.get('rate'),
                    flen=m(R['flen']), ap_vowel=m(R['ap']), tilt=m(R['tilt']), mv_in=m(R['mv_in']), mv_join=m(R['mv_j']), fin_period=m(R['fin'][2]), fin_q=m(R['fin'][3]))
        print('   point        ours     real (median speaker)'); [print('   %-10s %7.2f  %7.2f' % (k, v, P.get(k, float('nan')))) for k, v in ours.items()]
        json.dump({k: float(v) for k, v in ours.items()}, open('%s_%s_points.json' % (pre, name), 'w'))
