"""wd2: a guard for the search: the line's long-term tone (dB re 0.1-1 kHz in 350 Hz steps, 0.75-6.6 kHz, loud frames) against the real singers' Row.
over(y, sr, sex) -> how far outside one real spread it is, summed over the bands (0 = inside everywhere). python3 tone.py SEX FILE.. prints the profile"""
import os, sys, glob, json, numpy as np, soundfile as sf
D = '/home/claude/data/'; E = np.arange(750, 6251, 350); _R = {}
def prof(y, sr):
    n = int(.03 * sr); h = n // 2; w = np.hanning(n); X = np.stack([y[i:i + n] * w for i in range(0, len(y) - n, h)]); P = np.abs(np.fft.rfft(X, 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / sr); e = P.sum(1); P = P[e > np.percentile(e, 90) * 10 ** -1.5]; lo = P[:, (f > 100) & (f < 1000)].sum(1); P = P / lo[:, None]
    return np.array([10 * np.log10(np.median(P[:, (f >= a) & (f < a + 350)].sum(1)) + 1e-12) for a in E])
def ref(sex):
    if sex not in _R:
        c = D + 'tone_%s.npy' % sex
        if not os.path.exists(c):
            A = []
            for j in sorted(glob.glob(D + 'd105/vs_%s*_straight.json' % sex)): d = json.load(open(j)); p = d['phrases'][0]; x, sr = sf.read(d['take']['f']); x = x.mean(1) if x.ndim > 1 else x; A.append(prof(x[int(p['t0'] * sr):int(p['t1'] * sr)], sr))
            np.save(c, np.array(A))
        A = np.load(c); _R[sex] = np.median(A, 0), np.maximum(A.std(0), 3.)
    return _R[sex]
def over(y, sr, sex): m, s = ref(sex); return float(np.maximum(0, np.abs((prof(y, sr) - m) / s) - 1).sum())
if __name__ == '__main__':
    m, s = ref(sys.argv[1]); print('kHz   ' + ' '.join('%5.1f' % ((e + 175) / 1e3) for e in E)); print('real  ' + ' '.join('%5.0f' % v for v in m)); print('spread' + ' '.join('%5.0f' % v for v in s))
    for f in sys.argv[2:]: y, sr = sf.read(f); print('ours  ' + ' '.join('%+5.0f' % v for v in prof(y, sr) - m), ' over %.1f' % over(y, sr, sys.argv[1]), f[-26:])
