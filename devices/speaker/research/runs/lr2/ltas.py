"""lr2: "the mids are muddy on ours" (user 2026-12-09 13:14). Long-term spectra of the sung vowels, real VocalSet Row
(straight) vs ours (the Row bench, d108_today3), per singer: the power spectrum averaged over every vowel's middle
half, on 1/6-octave bands 100 Hz-8 kHz, in dB re the singer's own 100 Hz-5 kHz level. And the vowels' spectral
contrast: per vowel frame, the WORLD envelope's peak-to-valley spread over 0.3-3 kHz (sd after a straight line in
log-frequency is taken out): a muddy, smeared resonance pattern has less of it.
    python3 -I ltas.py -> ltas.pkl, prints the band differences"""
import json, glob, pickle
import numpy as np, soundfile as sf, pyworld as pw
from scipy.signal import resample_poly
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split()); FS = 24000; N = 2048
BANDS = 100 * 2 ** (np.arange(0, 6 * np.log2(8000 / 100) + 1) / 6)


def one(wav, ph):
    y, sr = sf.read(wav); y = y.mean(1) if y.ndim > 1 else y; y = resample_poly(y, FS, sr).astype(np.float64)
    P = np.zeros(N // 2 + 1); n = 0; con = []
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=1000, frame_period=5.0); sp = pw.cheaptrick(y, f0, t, FS)
    fr = np.fft.rfftfreq(N, 1 / FS); G = 300 * 2 ** (np.arange(0, 6 * np.log2(3000 / 300) + 1) / 12)
    for q in ph:
        if q[0] not in VOW: continue
        a, b = q[2] + (q[3] - q[2]) / 4, q[3] - (q[3] - q[2]) / 4
        for s0 in range(int(a * FS), int(b * FS) - N, N // 2):
            P += np.abs(np.fft.rfft(y[s0:s0 + N] * np.hanning(N))) ** 2; n += 1
        for i in range(int(a / 0.005), int(b / 0.005)):
            if f0[i] <= 0: continue
            e = np.interp(G, np.linspace(0, FS / 2, sp.shape[1]), 10 * np.log10(sp[i] + 1e-20))
            A = np.c_[np.ones(len(G)), np.log2(G)]; r = e - A @ np.linalg.lstsq(A, e, rcond=None)[0]; con.append(np.std(r))
    P /= max(n, 1); L = 10 * np.log10(P + 1e-20); ref = 10 * np.log10(P[(fr >= 100) & (fr < 5000)].mean())
    lt = np.array([10 * np.log10(P[(fr >= f / 2 ** (1 / 12)) & (fr < f * 2 ** (1 / 12))].mean() + 1e-20) - ref for f in BANDS])
    return lt, float(np.median(con))


out = {}
for tag, pat in (('real', '/home/claude/data/d105/vs_*_straight.json'), ('ours', '/home/claude/data/d108_today3/ours_*.json')):
    for jf in sorted(glob.glob(pat)):
        d = json.load(open(jf))
        if not d['phrases']: continue
        s = d['take']['singer']; sex = 'female' if 'female' in s else 'male'
        lt, c = one(d['take']['f'], [q for p in d['phrases'] for q in p['ph']])
        out.setdefault((tag, sex), []).append((s, lt, c))
pickle.dump(dict(out=out, bands=BANDS), open('/home/claude/speaker/devices/speaker/research/runs/lr2/ltas.pkl', 'wb'))
for sex in ('male', 'female'):
    R = np.array([x[1] for x in out[('real', sex)]]); O = np.array([x[1] for x in out[('ours', sex)]])
    d = np.median(O, 0) - np.median(R, 0)
    print(sex, 'ours - real (dB) by band:', ' '.join('%d:%+.1f' % (f, v) for f, v in zip(BANDS[::2], d[::2])))
    print(sex, 'contrast (dB sd, 0.3-3 kHz): real %.2f [%.2f %.2f]  ours %.2f [%.2f %.2f]' % (
        np.median([x[2] for x in out[('real', sex)]]), *np.percentile([x[2] for x in out[('real', sex)]], [25, 75]),
        np.median([x[2] for x in out[('ours', sex)]]), *np.percentile([x[2] for x in out[('ours', sex)]], [25, 75])))
