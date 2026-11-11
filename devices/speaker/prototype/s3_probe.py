"""S3 probe (Fable, stop point S3, 2026-11-11; plan revision 4 appendix). Held aa / ii / uu at 130 Hz, 5.7 cmH2O (aa also
7.76): closed-glottis resonance widths (v2.impulse), glottal flow AC / MFDR / spectral slope 0.5-4 kHz, vowel bands re
100-500 Hz. Usage (from prototype/): python3 s3_probe.py name:KEY=val,KEY=val ...   keys: BLL, WALL_R, A_ADD.
Measuring only: sets v2's module values for the run, changes nothing on disk."""
import cfg                                          # body.json -> environment, as every live module
import sys, os, json
import numpy as np, v2, score as SC
from scipy.signal import welch
BANDS = [(100, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, 5000), (5000, 8000), (8000, 12000)]
T = SC.targets()
def held(shape, f0, P0, dur=1.0):
    A, L = SC.frame_areas(T[shape], 47); nf = int(dur * v2.CPS); N = int(nf / v2.CPS * v2.FS)
    y, ug, ag = v2.synth(np.repeat(A[None], nf, 0), np.full(nf, L), np.zeros(nf), np.ones(nf), np.full(nf, float(f0)), v2.lung(N, P0))
    return y, ug, ag
def f0_of(u, fs):
    u = u - u.mean(); n = 1 << 18; S = np.abs(np.fft.rfft(u * np.hanning(len(u)), n)); f = np.fft.rfftfreq(n, 1 / fs)
    m = (f > 70) & (f < 500); return float(f[m][np.argmax(S[m])])
def harm(x, fs, F, fmax):
    n = 1 << 19; S = np.abs(np.fft.rfft(x * np.hanning(len(x)), n)); f = np.fft.rfftfreq(n, 1 / fs); out = []; k = 1
    while k * F < fmax:
        j = int(round(k * F / f[1])); w = max(2, int(0.03 * k * F / f[1])); out.append((k * F, 20 * np.log10(S[j - w:j + w + 1].max() + 1e-30))); k += 1
    return np.array(out)
def measure(shape, f0, P0):
    y, ug, ag = held(shape, f0, P0)
    u = ug[int(0.55 * v2.FS):int(0.95 * v2.FS)]; a = ag[int(0.55 * v2.FS):int(0.95 * v2.FS)]
    F = f0_of(u, v2.FS); du = np.diff(u) * v2.FS; H = harm(u, v2.FS, F, 4200)
    m = (H[:, 0] >= 500) & (H[:, 0] <= 4000); slope = float(np.polyfit(np.log2(H[m, 0]), H[m, 1], 1)[0])
    seg = np.asarray(y[int(0.55 * 44100):int(0.95 * 44100)], float); f, Pxx = welch(seg, 44100, nperseg=4096)
    lv = [10 * np.log10(Pxx[(f >= lo) & (f < hi)].sum() + 1e-30) for lo, hi in BANDS]
    return dict(F0=round(F, 1), AC=round(float(u.max() - u.min())), open_share=round(float(np.mean(a > 1e-6)), 2),
                MFDR=round(float(-du.min()) / 1000), slope=round(slope, 1), bands=[round(x - lv[0], 1) for x in lv[1:]])
for spec in sys.argv[1:]:
    name, _, kv = spec.partition(':')
    v2.BLL = 1.25; v2.WALL_R = 1375.0; v2.A_ADD = 0.05          # module values read at call time by synth / arrays / impulse
    for it in filter(None, kv.split(',')):
        k, val = it.split('='); setattr(v2, k, float(val))
    out = dict(cfg=name)
    for sh in ('aa', 'ii', 'uu'):
        A, L = SC.frame_areas(T[sh], 47)
        out[sh + '_closed'] = v2.peaks_bw(v2.impulse(A, L), 3600); out[sh + '_5.7'] = measure(sh, 130.0, 5.7)
    out['aa_7.76'] = measure('aa', 130.0, 7.76)
    print(json.dumps(out), flush=True)
