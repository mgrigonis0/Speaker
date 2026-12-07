"""d110: the timbre over time, held vowel by held vowel, ours vs the real singers on the same song (overnight plan B,
stage 1; user 08:26: "the un-organic sounding timbre (the frequency construction that the track gives)").
Per held vowel (aligned span >= 0.35 s, middle 60 %, voiced throughout), every 10 ms (2048-point window), each
partial k = 1..25 below 8 kHz: its level (dB, absolute) and frequency. Per partial over the note:
  coupling  dB per 100 cents: how its level follows the pitch's vibrato (regression on the vibrato part of the pitch,
            after a quadratic trend in time); a sharp resonance nearby makes it large (the partial runs along its slope)
  flicker   dB: the frame-to-frame spread left after the trend and the vibrato part (cycle-to-cycle life of the partial)
  level     dB re the note's strongest partial
    python3 -I d110_timbre.py  -> /home/claude/data/d110/timbre.pkl (one row per partial per held vowel)"""
import os, sys, json, glob, pickle
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
from d105_analyse import VOW
SR = 44100; OUT = '/home/claude/data/d110/'; os.makedirs(OUT, exist_ok=True)
SETS = [('real_straight', '/home/claude/data/d105/vs_*_straight.json'), ('real_vibrato', '/home/claude/data/d105/vs_*_vibrato.json'),
        ('ours', '/home/claude/data/d108%s/ours_*.json' % os.environ.get('D108_TAG', ''))]


def load(f):
    sr, x = wavfile.read(f); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
    return (resample_poly(x, SR, sr) if sr != SR else x) / (np.abs(x).max() + 1e-9)


def note_rows(y, t0, f0t, f0):
    """y: the take; t0: the core's start (s); f0t / f0: pitch track (s, Hz) -> rows"""
    n = 2048; hop = 441; w = np.hanning(n)
    nfr = int((len(y) - n) / hop)
    T = t0 + np.arange(nfr) * hop / SR + n / 2 / SR
    F = np.interp(T, f0t, f0)
    if nfr < 20 or (F <= 0).mean() > 0.05: return []
    ok = F > 0; F = np.interp(np.arange(nfr), np.where(ok)[0], F[ok])
    X = np.array([np.abs(np.fft.rfft(y[i * hop:i * hop + n] * w)) ** 2 for i in range(nfr)]); df = SR / n
    c = 1200 * np.log2(F / 440); tt = np.arange(nfr) * 0.01
    k_ = 19; pad = np.r_[c[k_ // 2:0:-1], c, c[-2:-k_ // 2 - 2:-1]]; ctr = np.convolve(pad, np.ones(k_) / k_, 'valid')[:nfr]
    vib = c - ctr; vib_pp = 2 * np.sqrt(2) * vib.std()
    rows = []; L = []
    for k in range(1, 26):
        fk = k * F
        if fk.max() > 8000: break
        b = np.round(fk / df).astype(int); wd = max(1, int(0.15 * F.mean() / df))
        L.append(10 * np.log10(np.array([X[i, max(bi - wd, 0):bi + wd + 1].max() for i, bi in enumerate(b)]) + 1e-20))
    if not L: return []
    L = np.array(L); top = np.median(L, 1).max()
    A = np.c_[np.ones(nfr), tt, tt ** 2, vib / 100.0]
    for k, Lk in enumerate(L, 1):
        coef, *_ = np.linalg.lstsq(A, Lk, rcond=None); res = Lk - A @ coef
        rows.append(dict(k=k, f=float(k * np.median(F)), level=float(np.median(Lk) - top), coupling=float(coef[3]),
                         flicker=float(np.std(np.diff(res)) / np.sqrt(2)), vib_pp=float(vib_pp)))
    return rows


def run():
    R = []
    for name, pat in SETS:
        for fj in sorted(glob.glob(pat)):
            d = json.load(open(fj)); X = np.load(fj.replace('.json', '_feat.npz')); tk = d['take']
            y = load(tk['f']); sg = tk['singer'].replace('ours_', ''); sex = 'woman' if sg.startswith('female') else 'man'
            for pi, p in enumerate(d['phrases']):
                f0 = X['f%d' % pi].astype(float); f0t = p['t0'] + np.arange(len(f0)) * 220 / SR
                for j, q in enumerate(p['ph']):
                    if q[0] not in VOW or q[3] - q[2] < 0.35: continue
                    a, b = q[2] + 0.2 * (q[3] - q[2]), q[3] - 0.2 * (q[3] - q[2])
                    for r in note_rows(y[int(a * SR):int(b * SR)], a, f0t, f0):
                        R.append(dict(set=name, singer=sg, sex=sex, vowel=q[0], idx=j, dur=q[3] - q[2], **r))
            print(name, os.path.basename(fj), len(R), flush=True)
    pickle.dump(R, open(OUT + 'timbre%s.pkl' % os.environ.get('D108_TAG', ''), 'wb')); print('rows', len(R))


if __name__ == '__main__':
    run()
