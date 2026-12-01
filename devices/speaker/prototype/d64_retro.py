"""d64: is our tongue tip curled back (user 02:42: "the tip pressed against the ceiling, but curved backwards a bit, which
gives a deeper harder tone")? Retroflexion's signatures (Stevens 1998 ch. 7; Hamann 2003): F3 (and F4) dip toward the
consonant, against the vowel itself (so a long tract's general low F3 cancels), and a lower, darker release burst.
Per t d n l between two vowels: dF3_in = F3 15 ms before the consonant - F3 at the preceding vowel's middle;
dF3_out = F3 15 ms after it - F3 at the next vowel's middle; for t d: the burst's spectral centroid 1-10 kHz in the
5 ms after the release (the steepest 2-8 kHz rise near the label's end).
    python3 d64_retro.py [lines:TAG]"""
import sys, numpy as np, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '.')
import d44_corpus as C, d60_rf3 as RF
from scipy.signal import resample_poly, butter, sosfiltfilt
VOW = RF.VOW
def F3(x, t):
    f = RF.formants(x, t)
    return float(f[2]) if f is not None and len(f) >= 3 and 1800 < f[2] < 3600 else np.nan
for src, mode in [('gt', 'speech'), ('gt', 'sung'), ('nus', 'sung')] + [(a, 'sung') for a in sys.argv[1:]]:
    R = {c: [] for c in ('t', 'd', 'n', 'l')}; Bc = {'t': [], 'd': []}
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != mode: continue
        ph = u['phones']; hits = [i for i in range(1, len(ph) - 1) if ph[i][2] in R and ph[i - 1][2] in VOW and ph[i + 1][2] in VOW]
        if not hits: continue
        try: x0, sr = u['load'](); x0 = np.asarray(x0, float)
        except Exception: continue
        if sr < 32000: continue
        x = resample_poly(x0, RF.FS, int(sr))
        hb = sosfiltfilt(butter(4, [2000, 8000], 'band', fs=sr, output='sos'), x0); h = int(0.001 * sr)
        Eh = 10 * np.log10(np.mean(hb[:len(hb) // h * h].reshape(-1, h) ** 2, 1) + 1e-14)
        for i in hits:
            a0, b0, c = ph[i]; va, vb = ph[i - 1], ph[i + 1]
            if va[1] - va[0] < 0.06 or vb[1] - vb[0] < 0.06: continue
            din = F3(x, a0 - 0.015) - F3(x, 0.5 * (va[0] + va[1])); dout = F3(x, b0 + 0.015) - F3(x, 0.5 * (vb[0] + vb[1]))
            R[c].append([din, dout])
            if c in Bc:
                j0, j1 = int((b0 - 0.025) * 1000), int((b0 + 0.01) * 1000)
                if j0 < 3 or j1 + 6 >= len(Eh): continue
                sm = np.convolve(Eh, np.ones(3) / 3, 'same'); r = j0 + int(np.argmax(np.diff(sm[j0:j1]))) + 1
                s = x0[r * h:(r + 5) * h] * np.hanning(5 * h)
                S = np.abs(np.fft.rfft(s, 8192)) ** 2; f = np.fft.rfftfreq(8192, 1 / sr); m = (f >= 1000) & (f <= 10000)
                Bc[c].append(float(np.sum(f[m] * S[m]) / (np.sum(S[m]) + 1e-20)))
    out = []
    for c, v in R.items():
        v = np.array(v)
        if len(v): out.append('%s n %3d dF3 in %+4.0f out %+4.0f' % (c, len(v), np.nanmedian(v[:, 0]), np.nanmedian(v[:, 1])))
    print('%-10s %-6s ' % (src, mode) + ' | '.join(out) + ' | burst centroid ' + ' '.join('%s %4.0f (%d)' % (c, np.median(b), len(b)) for c, b in Bc.items() if b))
