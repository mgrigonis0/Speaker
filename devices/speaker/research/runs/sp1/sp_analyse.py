"""sp1 stage C: what real speech does, in numbers, per sex (median across speakers of each speaker's median), over time
and sound by sound. Reads /home/claude/data/sp/train.pkl. With a wav list it measures those the same way (for ours).
    python3 -I sp_analyse.py                 -> points.txt
Points:
  1 pitch level and range (semitones, 5-95 %), per utterance
  2 declination (semitones per second, fitted over each phrase's voiced frames)
  3 phrase ends: the last stressed vowel to the end, semitones, for ',' '.' '?'
  4 accents: stressed vs unstressed vowels' f0 (semitones re the phrase's line)
  5 micro-pitch: the f0's wobble around its own 50 ms smooth (cents, sd) in vowels
  6 rate: phones per second (pauses out); phrase-final lengthening (the last syllable's vowel / the same vowel elsewhere)
  7 pauses: length at ',' and '.'
  8 durations of each phone class (ms)
  9 noise: aperiodicity in vowels (dB, low band) and in s / sh / f / th
 10 spectral tilt of vowels: coded-envelope energy 0.5-1 kHz vs 2-4 kHz (dB)
 11 how fast the envelope moves: frame-to-frame change of the envelope (dB per 5 ms) inside vowels vs at phone joins"""
import os, sys, pickle, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pyworld as pw
D = pickle.load(open('/home/claude/data/sp/train.pkl', 'rb')); PH = D['PH']
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
CLS = dict(stop='P B T D K G'.split(), fric='F V TH DH S Z SH ZH HH'.split(), affr=['CH', 'JH'], nasal=['M', 'N', 'NG'], liquid=['L', 'R'], glide=['W', 'Y'])
FS = 24000; FFT = pw.get_cheaptrick_fft_size(FS); FR = np.fft.rfftfreq(FFT, 1 / FS)


def st(x): return 12 * np.log2(x)


def per_utt(u):
    y = u['y']; lf = y[:, 60]; v = y[:, 61] > 0.5; idx = u['idx']; ph = u['ctx'][:, 2]; pf = u['pf']
    f0st = st(np.exp(lf)); R = {}
    if v.sum() > 20:
        a = f0st[v]; R['level'] = float(np.median(a)); R['range'] = float(np.percentile(a, 95) - np.percentile(a, 5))
    # phrases by phone features: a phrase ends at a phone with punctuation flags; use word-phrase index f[11]
    phr = pf[:, 11]; ends = pf[:, 8:11]
    dec, fin, acc_s, acc_u, wob, rate, flen, paus = [], {1: [], 2: [], 3: []}, [], [], [], [], [], {1: [], 2: []}
    for p in np.unique(phr):
        pi = np.where(phr == p)[0]; fr = np.isin(idx, pi) & v
        if fr.sum() > 40:
            t = np.where(fr)[0] * 0.005; c = np.polyfit(t, f0st[fr], 1); dec.append(c[0]); line = np.polyval(c, np.arange(len(v)) * 0.005)
            for i in pi:
                if PH[ph[i]] in VOW:
                    ff = (idx == i) & v
                    if ff.sum() >= 3:
                        d = float(np.mean(f0st[ff] - line[ff]))
                        (acc_s if pf[i, 1] else acc_u).append(d)
            pt = int(np.argmax(ends[pi[-1]])) + 1 if ends[pi[-1]].any() else 0
            sv = [i for i in pi if PH[ph[i]] in VOW and pf[i, 1]]
            if pt and sv:
                a0 = np.where((idx == sv[-1]) & v)[0]; a1 = np.where(np.isin(idx, pi) & v)[0]
                if len(a0) and len(a1): fin[pt].append(float(np.median(f0st[a1[-4:]]) - np.median(f0st[a0[:4]])))
    for i in range(len(ph)):
        n = PH[ph[i]]; L = u['dur'][i] * 5
        if n in VOW:
            ff = np.where((idx == i) & v)[0]
            if len(ff) >= 12:
                x = f0st[ff]; sm = np.convolve(x, np.ones(10) / 10, 'same'); wob.append(float(np.std((x - sm)[5:-5]) * 100))
        if n == 'pau':
            pt = int(np.argmax(pf[i, 8:11])) + 1 if pf[i, 8:11].any() else 0
            if pt in (1, 2): paus[pt].append(L)
    sp_ph = [i for i in range(len(ph)) if PH[ph[i]] not in ('sil', 'pau')]
    if sp_ph: R['rate'] = len(sp_ph) / (sum(u['dur'][i] for i in sp_ph) * 0.005)
    R.update(dec=dec, fin=fin, acc_s=acc_s, acc_u=acc_u, wob=wob, paus=paus)
    # durations by class, final lengthening
    dur = {}
    for i in sp_ph:
        n = PH[ph[i]]; k = 'vowel' if n in VOW else next((c for c, l in CLS.items() if n in l), None)
        if k: dur.setdefault(k, []).append(u['dur'][i] * 5)
    R['dur'] = dur
    fl = []
    for i in sp_ph:
        if PH[ph[i]] in VOW and pf[i, 7] == 0 and (pf[i, 8:11].any()):
            same = [u['dur'][j] for j in sp_ph if ph[j] == ph[i] and pf[j, 7] > 0]
            if same: fl.append(u['dur'][i] / np.median(same))
    R['flen'] = fl
    # noise and tilt and envelope speed
    ap, nz, tilt, mv_in, mv_j = [], {}, [], [], []
    sp = None
    for i in sp_ph:
        n = PH[ph[i]]; ff = np.where(idx == i)[0]
        if len(ff) < 4: continue
        mid = ff[len(ff) // 4: 3 * len(ff) // 4 + 1]
        if n in VOW: ap.append(float(np.median(y[mid, 62])))
        if n in ('S', 'SH', 'F', 'TH'): nz.setdefault(n, []).append(float(np.median(y[mid, 62:])))
        if n in VOW and len(mid) >= 2:
            S = 10 * np.log10(pw.decode_spectral_envelope(np.ascontiguousarray(y[mid, :60].astype(np.float64)), FS, FFT) + 1e-12).mean(0)
            tilt.append(float(S[(FR >= 2000) & (FR < 4000)].mean() - S[(FR >= 500) & (FR < 1000)].mean()))
            d = np.abs(np.diff(y[ff, 1:60], axis=0)).mean(1); mv_in.append(float(np.median(d)))
        if i + 1 < len(idx) and ff[-1] + 1 < len(y):
            mv_j.append(float(np.abs(y[ff[-1] + 1, 1:60] - y[ff[-1], 1:60]).mean()))
    R.update(ap=ap, nz=nz, tilt=tilt, mv_in=mv_in, mv_j=mv_j)
    return R


def main():
    by = {}
    for u in D['U']: by.setdefault(u['spk'], []).append(u)
    out = {'male': {}, 'female': {}}
    for s, us in by.items():
        sex = D['sex'][s]; Rs = [per_utt(u) for u in us[:40]]
        def med(key, sub=None):
            v = []
            for R in Rs:
                x = R.get(key)
                if x is None: continue
                if sub is not None: x = x.get(sub, [])
                v += list(x) if isinstance(x, list) else [x]
            return float(np.median(v)) if v else np.nan
        row = dict(level=med('level'), range=med('range'), dec=med('dec'), fin_comma=med('fin', 1), fin_period=med('fin', 2), fin_q=med('fin', 3),
                   acc=med('acc_s') - med('acc_u'), wob=med('wob'), rate=med('rate'), flen=med('flen'), pau_comma=med('paus', 1), pau_period=med('paus', 2),
                   ap_vowel=med('ap'), tilt=med('tilt'), mv_in=med('mv_in'), mv_join=med('mv_j'))
        for c in ('vowel',) + tuple(CLS): row['dur_' + c] = med('dur', c)
        for n in ('S', 'SH', 'F', 'TH'): row['noise_' + n] = med('nz', n)
        for k, v in row.items(): out[sex].setdefault(k, []).append(v)
    lines = ['points per sex: median across speakers [q1 q3], speakers: men %d, women %d' % (len(next(iter(out['male'].values()))), len(next(iter(out['female'].values()))))]
    for k in out['male']:
        m = np.array(out['male'][k]); f = np.array(out['female'][k])
        lines.append('%-12s men %8.2f [%7.2f %7.2f]   women %8.2f [%7.2f %7.2f]' % (k, np.nanmedian(m), np.nanpercentile(m, 25), np.nanpercentile(m, 75), np.nanmedian(f), np.nanpercentile(f, 25), np.nanpercentile(f, 75)))
    open(os.path.join(HERE, 'points.txt'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
    pickle.dump(out, open('/home/claude/data/sp/points.pkl', 'wb'))


if __name__ == '__main__':
    main()
