"""D23 (2026-11-18): a word of ours against real tokens of the same word (refs.py: sung + spoken, men), phone by phone.
Per phone (time-normalised): duration, voiced share, F0 (st re the word's median; its range and its largest 5 ms step),
level (dB re the word's max), F1 / F2 at 20 / 50 / 80 % for sonorants, the 0.5-1 / 1-2 / 2-4 / 4-8 kHz energy shares for
obstruents. Ours is flagged where it sits outside the real tokens' 10-90 % range. A picture: ours + 4 sung + 4 spoken,
wideband spectrograms 0-5 kHz with F0 (cyan, right axis 50-300 Hz) and phone marks.
    python3 word_compare.py LINE WAV [word ...]      (LINE a key of lines.LINES; WAV our render of it)
"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs, lines as LN, lyrics as LY, score as SC
SON = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw m n ng l r w y ax'.split())
OBS = set('p b t d k g f v th dh s z sh zh ch jh hh'.split())
BANDS = ((500, 1000), (1000, 2000), (2000, 4000), (4000, 8000))


def our_words(line):
    """-> [(word, a, b, [(a, b, phone)])] from the plan's timeline"""
    text, notes = LN.LINES[line]
    sy = LY.parse(text, notes); nt, vt, ev, T = SC.timeline(sy)
    words = [w.strip(',.!?').lower() for w in text.replace('-', ' - ').split()]
    # syllables to words: a '-' joins the next syllable to the same word
    toks = text.replace('-', ' - ').split(); wid = []; k = -1; join = False
    for tkn in toks:
        if tkn == '-': join = True; continue
        if not join: k += 1
        wid.append(k); join = False
    names = [w.strip(',.!?').lower() for w in text.replace('-', '').split()]
    ev = sorted(ev, key=lambda e: e[2]); ei = 0; out = {}
    t_note = 0.0
    for s, syl in enumerate(sy):
        midi, dur, on, vow, co = syl
        on_ev = []; co_ev = []
        for p in on:
            while ei < len(ev) and ev[ei][1].upper() not in (p, 'D' if p == 'JH' else p, 'T' if p == 'CH' else p): ei += 1
            if ei < len(ev): on_ev.append((ev[ei][2], ev[ei][3], p.lower())); ei += 1
            if p in ('JH', 'CH') and ei < len(ev) and ev[ei][1].upper() in ('ZH', 'SH'):
                on_ev[-1] = (on_ev[-1][0], ev[ei][3], p.lower()); ei += 1
        if on_ev: vs = on_ev[-1][1]
        elif s > 0: vs = out[s - 1][4][-1][1] if out[s - 1][4] else (out[s - 1][2] if out[s - 1][2] is not None else t_note)
        else: vs = t_note
        for p in co:
            while ei < len(ev) and ev[ei][1].upper() != p: ei += 1
            if ei < len(ev): co_ev.append((ev[ei][2], ev[ei][3], p.lower())); ei += 1
        t_note += dur
        ve = co_ev[0][0] if co_ev else None
        out[s] = (on_ev, vs, ve, vow[0].lower(), co_ev)
    # vowel end without a coda: the next syllable's first onset, or its note start
    res = {}
    for s in range(len(sy)):
        on_ev, vs, ve, v, co_ev = out[s]
        if ve is None:
            nx = out.get(s + 1)
            ve = (nx[0][0][0] if nx and nx[0] else (sum(x[1] for x in sy[:s + 1]))) if nx else vs + 0.4
        ph = on_ev + [(vs, ve, v)] + co_ev
        w = wid[s]; res.setdefault(w, []).extend(ph)
    return [(names[w], ph[0][0], ph[-1][1], ph) for w, ph in sorted(res.items())]


def feats(x, sr, t0, phones):
    s = parselmouth.Sound(x, sr)
    P = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=500)
    F = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    I = s.to_intensity(minimum_pitch=75, time_step=0.005)
    f0all = np.array([P.get_value_at_time(u) for u in np.arange(phones[0][0], phones[-1][1], 0.005) - t0])
    med = np.nanmedian(f0all) if np.isfinite(f0all).any() else np.nan
    imax = max(I.get_value(u) or -1e9 for u in np.arange(phones[0][0], phones[-1][1], 0.005) - t0)
    out = []
    for a, b, p in phones:
        ts = np.arange(a, b, 0.005) - t0
        if len(ts) < 2: ts = np.array([0.5 * (a + b) - t0])
        f0 = np.array([P.get_value_at_time(u) for u in ts]); v = np.isfinite(f0)
        st = 12 * np.log2(f0[v] / med) if v.any() and np.isfinite(med) else np.array([])
        r = dict(p=p, dur=b - a, voiced=float(v.mean()), f0=float(np.median(st)) if len(st) else np.nan,
                 f0rng=float(st.max() - st.min()) if len(st) > 1 else np.nan, f0step=float(np.abs(np.diff(st)).max()) if len(st) > 2 else np.nan,
                 lev=float(np.nanmedian([I.get_value(u) or np.nan for u in ts])) - imax)
        if p in SON:
            for q in (0.2, 0.5, 0.8):
                u = a + q * (b - a) - t0; r['F1_%d' % (q * 100)] = F.get_value_at_time(1, u); r['F2_%d' % (q * 100)] = F.get_value_at_time(2, u)
        if p in OBS:
            seg = x[int((a - t0) * sr):int((b - t0) * sr)]
            if len(seg) >= 64:
                S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 4096)) ** 2; fr = np.fft.rfftfreq(4096, 1 / sr)
                e = np.array([S[(fr >= lo) & (fr < hi)].sum() for lo, hi in BANDS]) + 1e-20
                for (lo, hi), v_ in zip(BANDS, 10 * np.log10(e / e.sum())): r['b%d' % (lo // 100)] = float(v_)
        out.append(r)
    return out


def compare(line, wav, words=None, n_real=40, fig=True, outdir=None):
    import soundfile as sf
    y, sr = sf.read(wav); y = y if y.ndim == 1 else y.mean(1)
    report = {}
    for name, a, b, ph in our_words(line):
        if words and name not in words: continue
        seq = [p for _, _, p in ph]
        ours = feats(y[int((a - 0.15) * sr):int((b + 0.15) * sr)], sr, a - 0.15, ph)
        real = []
        for mode in ('sung', 'spoken'):
            toks = [t for t in refs.find(name, mode=mode) if [q for _, _, q in t['phones']] == seq]
            toks = sorted(toks, key=lambda t: (t['src'] != 'gts', t['src'] != 'nus'))[:n_real]
            for t in toks:
                try:
                    x, s_, t0 = refs.load(t); real.append((mode, t, feats(x, s_, t0, t['phones'])))
                except Exception as e:
                    pass
        rows = []
        for k, r in enumerate(ours):
            R = [rf[k] for _, _, rf in real]
            for key, v in r.items():
                if key == 'p' or not isinstance(v, float) or not np.isfinite(v): continue
                vals = np.array([q.get(key, np.nan) for q in R], float); vals = vals[np.isfinite(vals)]
                if len(vals) < 4: continue
                lo, md, hi = np.percentile(vals, [10, 50, 90])
                rows.append((r['p'], key, round(v, 2), round(md, 2), round(lo, 2), round(hi, 2), bool(v < lo or v > hi)))
        report[name] = dict(phones=seq, n_sung=sum(m == 'sung' for m, _, _ in real), n_spoken=sum(m == 'spoken' for m, _, _ in real), rows=rows)
        print('\n== %s %s  (real: %d sung, %d spoken)' % (name, seq, report[name]['n_sung'], report[name]['n_spoken']))
        for p, key, v, md, lo, hi, out_ in rows:
            if out_: print('   OUT  %-3s %-7s ours %8.2f   real median %8.2f  (10-90 %% %8.2f .. %8.2f)' % (p, key, v, md, lo, hi))
        if fig: picture(name, y, sr, a, b, ph, real, outdir)
    return report


def picture(name, y, sr, a, b, ph, real, outdir):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from scipy.signal import stft
    sel = [r for r in real if r[0] == 'sung'][:4] + [r for r in real if r[0] == 'spoken'][:4]
    fig, ax = plt.subplots(3, 3, figsize=(18, 10)); ax = ax.flat
    items = [('OURS', y[int((a - 0.1) * sr):int((b + 0.1) * sr)], sr, a - 0.1, ph)]
    for mode, t, _ in sel:
        x, s_, t0 = refs.load(t, pad=0.1); items.append(('%s %s %s' % (mode, t['src'], t['speaker']), x, s_, t0, t['phones']))
    for k, (lab, x, s_, t0, phs) in enumerate(items[:9]):
        f, tt, Z = stft(x, s_, nperseg=int(0.008 * s_) * 2, noverlap=int(0.008 * s_) * 2 - int(0.002 * s_))
        D = 20 * np.log10(np.abs(Z) + 1e-9); D -= D.max()
        ax[k].imshow(D[f < 5000], origin='lower', aspect='auto', extent=[0, len(x) / s_, 0, 5000], vmin=-65, vmax=0, cmap='magma')
        P = parselmouth.Sound(x, s_).to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=500)
        f0 = P.selected_array['frequency']; f0[f0 == 0] = np.nan
        ax2 = ax[k].twinx(); ax2.plot(P.xs(), f0, 'c.', ms=2); ax2.set_ylim(50, 300)
        for c, d, p in phs:
            ax[k].axvline(c - t0, color='w', lw=0.5); ax[k].text(c - t0 + 0.003, 4700, p, color='w', fontsize=9)
        ax[k].set_title(lab, fontsize=10)
    for k in range(len(items), 9): ax[k].axis('off')
    plt.tight_layout(); d = outdir or os.path.join(HERE, '..', 'research', 'runs', 'd23')
    os.makedirs(d, exist_ok=True); plt.savefig(os.path.join(d, 'word_%s.png' % name), dpi=55); plt.close()


if __name__ == '__main__':
    rep = compare(sys.argv[1], sys.argv[2], sys.argv[3:] or None)
    d = os.path.join(HERE, '..', 'research', 'runs', 'd23'); os.makedirs(d, exist_ok=True)
    json.dump(rep, open(os.path.join(d, 'words_%s.json' % sys.argv[1]), 'w'), indent=1)
