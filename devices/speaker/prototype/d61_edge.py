"""d61: the consonants' edge. User 22:06: "all of the pronunciation is made very smooth and buttery. there's no edge on
consonant singing ... compare the model to some real world spoken English". Men: GTSinger speech (the same lyrics
spoken), GTSinger sung, ours. Per consonant between two vowels (V C V), by class:
  dip   the 0.1-8 kHz level's minimum inside the consonant re the mean of the two vowels' middles (dB; deeper = the
        consonant cuts the sound)
  rise  the steepest rise of that level (dB per 10 ms, 10 ms windows every 2 ms) in -15..+25 ms of the consonant's end
        (how sudden the vowel comes back)
  fall  the steepest fall in -25..+15 ms of the consonant's start
  hf    2-8 kHz peak in the consonant re the vowels' 2-8 kHz (its noise/burst against the vowels)
    python3 d61_edge.py [ours:TAG ...]"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.signal import butter, sosfiltfilt
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd61'); os.makedirs(OUT, exist_ok=True)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
CLS = {'stop-': ('p', 't', 'k'), 'stop+': ('b', 'd', 'g'), 'nasal': ('m', 'n', 'ng'), 'fric-': ('s', 'sh', 'f', 'th', 'hh'),
       'fric+': ('z', 'zh', 'v', 'dh'), 'liquid': ('l', 'r', 'w', 'y')}
CL = {p: c for c, ps in CLS.items() for p in ps}


def lev(y, sr, hop=0.002, win=0.010):
    h, w = int(hop * sr), int(win * sr); n = (len(y) - w) // h
    c = np.r_[0, np.cumsum(y ** 2)]; i = np.arange(n) * h
    return 10 * np.log10((c[i + w] - c[i]) / w + 1e-14)


def measure(src, mode):
    import d44_corpus as C
    R = {c: [] for c in CLS}
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != mode: continue
        ph = u['phones']
        hits = [i for i in range(1, len(ph) - 1) if ph[i][2] in CL and ph[i - 1][2] in VOW and ph[i + 1][2] in VOW]
        if not hits: continue
        try: x, sr = u['load'](); x = np.asarray(x, float)
        except Exception: continue
        if sr < 32000: continue
        L = lev(sosfiltfilt(butter(4, [100, 8000], 'band', fs=sr, output='sos'), x), sr)
        H = lev(sosfiltfilt(butter(4, [2000, 8000], 'band', fs=sr, output='sos'), x), sr)
        f = lambda t: int(round((t - 0.005) / 0.002))
        for i in hits:
            a0, b0, p0 = ph[i]; va, vb = ph[i - 1], ph[i + 1]
            if b0 - a0 < 0.02 or va[1] - va[0] < 0.04 or vb[1] - vb[0] < 0.04: continue
            m1, m2 = 0.5 * (va[0] + va[1]), 0.5 * (vb[0] + vb[1])
            j1, j2, ja, jb = f(m1), f(m2), f(a0), f(b0)
            if j1 - 5 < 0 or j2 + 5 >= len(L): continue
            vl = 0.5 * (np.mean(L[j1 - 5:j1 + 5]) + np.mean(L[j2 - 5:j2 + 5])); vh = 0.5 * (np.mean(H[j1 - 5:j1 + 5]) + np.mean(H[j2 - 5:j2 + 5]))
            dip = np.min(L[ja:jb + 1]) - vl
            d = (L[5:] - L[:-5])                       # dB per 10 ms
            r0, r1 = f(b0 - 0.015), f(b0 + 0.025); q0, q1 = f(a0 - 0.025), f(a0 + 0.015)
            if r1 >= len(d) or q0 < 0: continue
            rise = np.max(d[r0:r1]); fall = -np.min(d[q0:q1])
            hf = np.max(H[ja:jb + 1]) - vh
            R[CL[p0]].append([dip, rise, fall, hf])
    return {c: np.array(v) for c, v in R.items()}


if __name__ == '__main__':
    srcs = [('gt', 'speech'), ('gt', 'sung')] + [(a, 'sung') for a in sys.argv[1:]]
    S = {}
    for src, mode in srcs:
        fn = os.path.join(OUT, 'edge_%s_%s.json' % (src.replace(':', '_'), mode))
        if os.path.exists(fn) and not src.startswith('ours'): R = {k: np.array(v) for k, v in json.load(open(fn)).items()}
        else: R = measure(src, mode); json.dump({k: v.tolist() for k, v in R.items()}, open(fn, 'w'))
        S['%s %s' % (src, mode)] = R
    print('%-7s %-18s %5s %7s %7s %7s %7s' % ('class', 'source', 'n', 'dip', 'rise', 'fall', 'hf'))
    for c in CLS:
        for k, R in S.items():
            v = R[c]
            if len(v) < 3: print('%-7s %-18s %5d' % (c, k, len(v))); continue
            print('%-7s %-18s %5d %+7.1f %7.1f %7.1f %+7.1f' % (c, k, len(v), *np.median(v, 0)))
