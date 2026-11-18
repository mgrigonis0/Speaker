"""D24: stop release spectra on the fast bench (the men's own phrases, timed to them): per stop token, the band shares
0.5-1 / 1-2 / 2-4 / 4-8 kHz from 4 ms before to 20 ms after its label's end, ours vs the man's same token.
    python3 d24_bench_burst.py TAG"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, bench as BE
B = ((500, 1000), (1000, 2000), (2000, 4000), (4000, 8000))
def sh(x):
    x = x * np.hanning(len(x)); S = np.abs(np.fft.rfft(x, 4096)) ** 2; fr = np.fft.rfftfreq(4096, 1 / 44100.0)
    e = np.array([S[(fr >= lo) & (fr < hi)].sum() for lo, hi in B]) + 1e-20; return 10 * np.log10(e / e.sum())
tag = sys.argv[1]; R = {}
for name, idx in BE.FAST:
    fn = os.path.join(HB.REN, 'hb_%s_p%02d_%s' % (name, idx, tag)); J = json.load(open(fn + '.json'))
    seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
    _, yo = HB.read_wav(fn + '.wav'); _, ym = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (name, idx)))
    for i, (a, b, p) in enumerate(seg[:-1]):
        if p not in ('p', 't', 'k', 'b', 'd', 'g') or seg[i + 1][2] not in HB.VOWELS: continue
        w = slice(int((b - 0.004) * 44100), int((b + 0.020) * 44100))
        R.setdefault(p, []).append((sh(yo[w]), sh(ym[w])))
for p, L in sorted(R.items()):
    o = np.median([a for a, b in L], 0); m = np.median([b for a, b in L], 0)
    print('%s n %2d  ours %s  man %s  err %.1f dB' % (p, len(L), np.round(o, 1), np.round(m, 1), np.mean(np.abs(o - m))))
