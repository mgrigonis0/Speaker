"""d39: how bright are sung vowels? Level above 1.5 kHz (1.5-8 kHz) re broadband, the vowel's middle 40 %, per vowel:
NUS-48E men (sung) vs our renders (prefix.npy / .json / .art.pkl; the vowel = its target time to the next event).
    python3 d39_vtilt.py men | ours <prefix> ...  -> per-vowel medians"""
import os, sys, glob, json, pickle, numpy as np
from scipy.signal import butter, sosfiltfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
def db(s): return 10 * np.log10(np.mean(s ** 2) + 1e-20)
def tilt(x, sr, a, b):
    s = x[int((a + 0.3 * (b - a)) * sr):int((a + 0.7 * (b - a)) * sr)]
    if len(s) < int(0.03 * sr): return None
    h = sosfiltfilt(butter(4, [1500, 8000], 'bandpass', fs=sr, output='sos'), s)
    return db(h) - db(s)
def men():
    import atlas as AT
    from scipy.io import wavfile
    R = {}
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        if (os.path.basename(lab).split('_')[0] in AT.MEN) != (os.environ.get('SEX', 'M') == 'M'): continue
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x
        for l in open(lab):
            a, b, p = l.split(); a, b = float(a), float(b)
            if p in V and b - a > 0.15:
                t = tilt(x, sr, a, b)
                if t is not None: R.setdefault(p, []).append(t)
    return R
INV = {'a': 'aa', 'ae': 'ae', 'ah': 'ah', 'o': 'ao', 'e': 'eh', 'er': 'er', 'i': 'iy', 'ih': 'ih', 'u': 'uw', 'uh': 'uh'}
def ours(prefixes):
    R = {}
    for p in prefixes:
        x = np.load(p + '.npy'); sr = json.load(open(p + '.json'))['fs']; art = pickle.load(open(p + '.art.pkl', 'rb'))
        ev = sorted(art['events'], key=lambda e: e[2]); vt = art['vowel_targets']
        for k, (t, v) in enumerate(vt):
            nxt = min([e[2] for e in ev if e[2] > t + 0.02] + [vt[k + 1][0] if k + 1 < len(vt) else t + 0.4])
            if nxt - t > 0.15:
                tl = tilt(x, sr, t, nxt)
                if tl is not None: R.setdefault(v, []).append(tl)
    return R
if __name__ == '__main__':
    R = men() if sys.argv[1] == 'men' else ours(sys.argv[2:])
    allv = [q for v in R.values() for q in v]
    print('all n %d median %.1f' % (len(allv), np.median(allv)))
    for v in sorted(R, key=lambda v: -len(R[v]))[:12]: print('  %-4s n %4d  %.1f' % (v, len(R[v]), np.median(R[v])))
