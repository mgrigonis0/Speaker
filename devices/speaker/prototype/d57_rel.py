"""d57: voiceless stop releases (p t k, then a vowel or w r l y), men sung, singers vs ours. Release = the 1 ms frame of the
steepest 2-8 kHz rise within -25..+10 ms of the stop label's end. Measured re the next vowel's middle (its own band):
  burst     2-8 kHz peak in 0..5 ms (1 ms frames)
  fric      2-8 kHz mean 5..20 ms, asp 20..40 ms
  vot       ms from the release to the 0.1-1 kHz band reaching (vowel's middle - 10 dB)
  crest     the 1-11 kHz band's peak |x| / rms over -2..+8 ms (an impulse = high; a noise burst ~3-4)
  rise      ms for the 2-8 kHz band to go from its -20 dB point to its peak (how sudden)
Medians (and quartiles). python3 d57_rel.py [ours:TAG ...]   singers cached in research/runs/d57/rel_singers2.json"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.signal import butter, sosfiltfilt
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd57'); os.makedirs(OUT, exist_ok=True)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
NEXT = VOW | {'w', 'r', 'l', 'y'}
STOPS = ('p', 't', 'k')
KEYS = ('burst', 'fric', 'asp', 'vot', 'crest', 'rise')


def env(y, sr, h):
    return np.array([10 * np.log10(np.mean(y[i:i + h] ** 2) + 1e-14) for i in range(0, len(y) - h, h)])


def measure(src, verbose=False):
    import d44_corpus as C
    R = {s: [] for s in STOPS}; W = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        hits = [i for i in range(len(ph) - 1) if ph[i][2] in STOPS and ph[i + 1][2] in NEXT]
        if not hits: continue
        try:
            x, sr = u['load'](); x = np.asarray(x, float)
            if sr < 32000: continue
        except Exception: continue
        bp = lambda lo, hi: sosfiltfilt(butter(4, [lo, min(hi, 0.45 * sr)], 'band', fs=sr, output='sos'), x)
        hi_, lo_, wb = bp(2000, 8000), bp(100, 1000), bp(1000, 11000)
        h = int(0.001 * sr); Eh = env(hi_, sr, h); El = env(lo_, sr, h)
        for i in hits:
            a0, b0, p0 = ph[i]; nv = [q for q in ph[i + 1:i + 3] if q[2] in VOW]
            if not nv: continue
            vm = 0.5 * (nv[0][0] + nv[0][1]); iv = int(vm * 1000)
            if iv + 15 >= len(Eh): continue
            vh = np.mean(Eh[iv - 15:iv + 15]); vl = np.mean(El[iv - 15:iv + 15])
            j0, j1 = int((b0 - 0.025) * 1000), int((b0 + 0.010) * 1000)
            if j0 < 3 or j1 + 45 >= len(Eh): continue
            sm = np.convolve(Eh, np.ones(3) / 3, 'same'); d = np.diff(sm[j0:j1]); r = j0 + int(np.argmax(d)) + 1
            ic = int(0.5 * (a0 + b0) * 1000)          # a real voiceless closure: its middle quiet in both bands, >= 30 ms long
            if b0 - a0 < 0.03 or np.mean(El[ic - 5:ic + 5]) > vl - 25 or np.mean(Eh[ic - 5:ic + 5]) > vh - 20: continue
            if np.mean(El[r - 3:r]) > vl - 15: continue   # voicing already on at the 'release': not a release
            burst = np.max(Eh[r:r + 5]) - vh; fric = np.mean(Eh[r + 5:r + 20]) - vh; asp = np.mean(Eh[r + 20:r + 40]) - vh
            on = np.where(El[r:r + 150] > vl - 10)[0]; vot = float(on[0]) if len(on) else np.nan
            s0, s1 = int((r - 2) * h), int((r + 8) * h); seg = wb[s0:s1]
            crest = float(np.abs(seg).max() / (np.sqrt(np.mean(seg ** 2)) + 1e-12)) if len(seg) else np.nan
            pk = r + int(np.argmax(Eh[r:r + 5])); lo = np.where(Eh[max(pk - 20, 0):pk] < Eh[pk] - 20)[0]
            rise = float(20 - lo[-1]) if len(lo) else np.nan
            R[p0].append([burst, fric, asp, vot, crest, rise]); W.append((u['id'], p0, round(b0, 3)))
    return {s: np.array(v) for s, v in R.items()}, W


def summ(R):
    return {s: dict(n=len(v), **{k: [float(np.nanpercentile(v[:, j], q)) for q in (25, 50, 75)] for j, k in enumerate(KEYS)})
            for s, v in R.items() if len(v)}


def singers():
    fn = os.path.join(OUT, 'rel_singers2.json')
    if os.path.exists(fn): return json.load(open(fn))
    Rs = {s: [] for s in STOPS}
    for src in ('gt', 'nus'):
        R, W = measure(src)
        for s in STOPS:
            if len(R[s]): Rs[s].append(R[s])
    S = summ({s: np.vstack(v) for s, v in Rs.items() if v}); json.dump(S, open(fn, 'w'), indent=1); return S


def show(name, S):
    print('== %s' % name)
    for s, d in S.items():
        print('  %s n %3d  ' % (s, d['n']) + '  '.join('%s %6.1f [%5.1f %5.1f]' % (k, d[k][1], d[k][0], d[k][2]) for k in KEYS))


if __name__ == '__main__':
    show('singers (men, sung)', singers())
    for a in sys.argv[1:]:
        R, W = measure(a); show(a, summ(R))
        if os.environ.get('LIST'): print(W)
