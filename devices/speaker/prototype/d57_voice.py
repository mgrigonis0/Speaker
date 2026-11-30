"""d57 (step 2's target): when the voice comes back after a voiceless consonant, from the sound (not the labels).
Men sung. Joins: C in (s sh f th | p t k), then a vowel ('V') or a sonorant w r l y m n ('S').
  fricative: end = last 1 ms frame after its middle with 2-8 kHz within 10 dB of its middle's
  stop:      end = the release (steepest 2-8 kHz rise within -25..+10 ms of the label's end), real closures only
  von  = first frame from the consonant's middle where 0.1-1 kHz is within 10 dB of the next vowel's middle AND the
         20 ms around it is periodic (normalised autocorrelation peak at 2.5-12.5 ms > 0.5)
  gap  = von - end (ms): > 0 a silence (or bare breath) between the noise and the voice, < 0 the voice overlaps the noise
  low  = 0.1-1 kHz at end+5 ms re the vowel (how much voice is already there)
    python3 d57_voice.py [ours:TAG ...]      singers cached in research/runs/d57/voice_singers3.json
    as a module: groups(src) -> {key: array(n, 3)} with keys like 's>S', 't>V'; summ(); dist(S, O)"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.signal import butter, sosfiltfilt
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd57'); os.makedirs(OUT, exist_ok=True)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
SON = {'w', 'r', 'l', 'y', 'm', 'n'}
FRIC = {'s', 'sh', 'f', 'th'}; STOP = {'p', 't', 'k'}
KEYS = ('gap', 'low', 'dur')


def env(y, h):
    n = len(y) // h; return 10 * np.log10(np.mean(y[:n * h].reshape(n, h) ** 2, 1) + 1e-14)


def periodic(x, sr, t):
    """Boersma 1993: the Hann-windowed autocorrelation divided by the window's own, peak at 2.5-12.5 ms (80-400 Hz) > 0.5,
    over 30 ms (>= 2.4 periods at 80 Hz; an uncorrected 20 ms window failed a steady C3 vowel)"""
    a, b = int((t - 0.015) * sr), int((t + 0.015) * sr)
    if a < 0 or b > len(x): return False
    w = np.hanning(b - a); f = (x[a:b] - x[a:b].mean()) * w
    def ac(s):
        S = np.fft.rfft(s, 2 * len(s)); r = np.fft.irfft(np.abs(S) ** 2)[:len(s)]; return r / (r[0] + 1e-20)
    r = ac(f) / (ac(w) + 1e-20)
    lo, hi = int(sr / 400), int(sr / 80)
    return r[lo:hi].max() > 0.5


def measure(x, sr, ph, R):
    """add this utterance's joins to R {key: [[gap, low, dur], ...]}"""
    hits = [i for i in range(len(ph) - 1) if ph[i][2] in FRIC | STOP and ph[i + 1][2] in VOW | SON]
    if not hits: return R
    h = int(0.001 * sr)
    Eh = env(sosfiltfilt(butter(4, [2000, 8000], 'band', fs=sr, output='sos'), x), h)
    El = env(sosfiltfilt(butter(4, [100, 1000], 'band', fs=sr, output='sos'), x), h)
    for i in hits:
        a0, b0, p0 = ph[i]; nv = [q for q in ph[i + 1:i + 3] if q[2] in VOW]
        if not nv or b0 - a0 < 0.03: continue
        iv = int(0.5 * (nv[0][0] + nv[0][1]) * 1000)
        if iv + 15 >= len(El): continue
        vl = np.mean(El[iv - 15:iv + 15]); im = int(0.5 * (a0 + b0) * 1000)
        if p0 in FRIC:
            fm = np.mean(Eh[im - 5:im + 5])
            if np.mean(El[im - 5:im + 5]) > vl - 15: continue        # voiced through its middle: not a voiceless one
            j = im; lim = min(len(Eh) - 1, int(b0 * 1000) + 80)
            while j < lim and Eh[j + 1] > fm - 10: j += 1
            end = j
        else:
            if np.mean(El[im - 5:im + 5]) > vl - 25: continue
            j0, j1 = int((b0 - 0.025) * 1000), int((b0 + 0.010) * 1000)
            if j0 < 3 or j1 + 5 >= len(Eh): continue
            sm = np.convolve(Eh, np.ones(3) / 3, 'same'); end = j0 + int(np.argmax(np.diff(sm[j0:j1]))) + 1
            if np.mean(El[end - 3:end]) > vl - 15: continue   # voicing already on at the 'release': not a release (as d57_rel)
        von = None
        for j in range(im, min(len(El), iv)):
            if El[j] > vl - 10 and periodic(x, sr, j / 1000.0): von = j; break
        if von is None: continue
        key = '%s>%s' % (p0, 'V' if ph[i + 1][2] in VOW else 'S')
        R.setdefault(key, []).append([von - end, (El[end + 5] - vl) if end + 5 < len(El) else np.nan, (b0 - a0) * 1000])
    return R


def groups(src):
    import d44_corpus as C
    R = {}
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        if not any(p[2] in FRIC | STOP for p in u['phones']): continue
        try:
            x, sr = u['load'](); x = np.asarray(x, float)
            if sr < 32000: continue
        except Exception: continue
        measure(x, sr, u['phones'], R)
    return {k: np.array(v) for k, v in R.items()}


def summ(R):
    return {k: dict(n=len(v), **{q: [float(np.nanpercentile(v[:, j], p)) for p in (25, 50, 75)] for j, q in enumerate(KEYS)})
            for k, v in sorted(R.items())}


def singers():
    fn = os.path.join(OUT, 'voice_singers3.json')
    if os.path.exists(fn): return json.load(open(fn))
    A = {}
    for src in ('gt', 'nus'):
        for k, v in groups(src).items(): A.setdefault(k, []).append(v)
    S = summ({k: np.vstack(v) for k, v in A.items()}); json.dump(S, open(fn, 'w'), indent=1); return S


def dist(S, O, keys=None):
    """mean |median gap difference| (ms) over the groups both have (n >= 3 ours), weighted equally"""
    d = [abs(O[k]['gap'][1] - S[k]['gap'][1]) for k in (keys or O) if k in S and k in O and O[k]['n'] >= 3]
    return float(np.mean(d)) if d else None


def show(name, S, ref=None):
    print('== %s' % name)
    for k, d in S.items():
        r = ' (singers %+5.0f)' % ref[k]['gap'][1] if ref and k in ref else ''
        print('  %-5s n %4d  gap %+5.0f ms [%+4.0f %+4.0f]%s  low@end+5 %6.1f  dur %4.0f' % (k, d['n'], d['gap'][1], d['gap'][0], d['gap'][2], r, d['low'][1], d['dur'][1]))


if __name__ == '__main__':
    S = singers(); show('singers (men, sung)', S)
    for a in sys.argv[1:]:
        O = summ(groups(a)); show(a, O, S); print('  dist %.1f ms' % dist(S, O))
