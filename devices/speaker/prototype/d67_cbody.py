"""d67: every consonant's tongue body in context, ours vs real English (user 07:22: "all of the consonants, where
applicable, need to be hardened ... the N in 'when' has the softness symbol on it ... measuring all producible
consonants where it's applicable by word phonetics").
A consonant's body shows in the vowel's formant transition at its edge (Delattre 1955; Sussman's locus equations):
dF2 = F2 at the vowel's edge (15 ms inside it) - F2 at the vowel's middle, likewise dF3, for each consonant on each
side (VC: the vowel before it, CV: after it) and each vowel class (front: iy ih ey eh ae; back: aa ao ow uh uw; mid:
ah er ay aw oy). Relative to the vowel itself, so our long tract's general darkness (d62) cancels. Softer (palatalized,
the body fronted) = dF2 higher than the reals'; harder (velarized) = lower. Men: GTSinger tenor speech / sung, NUS sung,
ours (lines:TAG: the 289 GTSinger phrases sung by our body).
    python3 d67_cbody.py [lines:TAG ...]   -> research/runs/d67/cbody_<src>.json"""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, d60_rf3 as RF
from scipy.signal import resample_poly
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd67'); os.makedirs(OUT, exist_ok=True)
FRONT = {'iy', 'ih', 'ey', 'eh', 'ae'}; BACK = {'aa', 'ao', 'ow', 'uh', 'uw'}; MID = {'ah', 'er', 'ay', 'aw', 'oy'}
VOW = FRONT | BACK | MID
OFFS = [float(v) for v in os.environ.get('D67_OFF', '0.015').split(',')]   # ms into the vowel (a trajectory when several)
# D67_LM=1: measure from the acoustic landmark, not the label (labels differ: a human labeller starts the vowel at its first
# pulse after the release, our plan at the release's start): the steepest level rise (CV) / fall (VC) of 0.1-8 kHz
# (10 ms windows, 2 ms steps) within 40 ms of the label's boundary (Stevens' landmarks)
LM = os.environ.get('D67_LM', '0') == '1'
CONS = ('p', 'b', 'm', 'f', 'v', 'th', 'dh', 't', 'd', 'n', 's', 'z', 'l', 'r', 'sh', 'zh', 'ch', 'jh', 'k', 'g', 'ng', 'w', 'y', 'hh')


def fm(x, t):
    f = RF.formants(x, t)
    return (f[1], f[2]) if f is not None and len(f) >= 3 and f[0] < 1000 else (np.nan, np.nan)


def measure(src, mode):
    R = {}
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != mode: continue
        ph = u['phones']
        try: x, sr = u['load'](); x = resample_poly(np.asarray(x, float), RF.FS, int(sr))
        except Exception: continue
        if LM:
            h = int(0.002 * RF.FS); w_ = int(0.010 * RF.FS); cs = np.r_[0, np.cumsum(x ** 2)]
            nfr = (len(x) - w_) // h; Lv = 10 * np.log10((cs[np.arange(nfr) * h + w_] - cs[np.arange(nfr) * h]) / w_ + 1e-14)
            dL = np.r_[0, Lv[5:] - Lv[:-5], np.zeros(4)]     # dB per 10 ms, centred
            def landmark(t, rise):
                j0, j1 = max(0, int((t - 0.04) / 0.002)), min(len(dL) - 1, int((t + 0.04) / 0.002))
                if j1 <= j0: return t
                seg = dL[j0:j1]; j = j0 + int(np.argmax(seg) if rise else np.argmin(seg))
                return j * 0.002 + 0.005
        for i, (a, b, c) in enumerate(ph):
            if c not in CONS: continue
            for side, j in (('VC', i - 1), ('CV', i + 1)):
                if j < 0 or j >= len(ph) or ph[j][2] not in VOW: continue
                va, vb, v = ph[j]
                if vb - va < 0.08: continue
                cls = 'front' if v in FRONT else 'back' if v in BACK else 'mid'
                m = [fm(x, t) for t in (0.5 * (va + vb) - 0.01, 0.5 * (va + vb), 0.5 * (va + vb) + 0.01)]
                m2 = np.nanmedian([q[0] for q in m]); m3 = np.nanmedian([q[1] for q in m])
                if not np.isfinite(m2) or vb - va < 2 * max(OFFS) + 0.02: continue
                row = []
                ref_t = (landmark(vb, False) if LM else vb) if side == 'VC' else (landmark(va, True) if LM else va)
                for o in OFFS:
                    e2, e3 = fm(x, ref_t - o if side == 'VC' else ref_t + o); row += [e2 - m2, e3 - m3]
                if np.isfinite(row[0]):
                    R.setdefault('%s %s %s' % (c, side, cls), []).append(row)
    return {k: np.array(v).tolist() for k, v in R.items()}


def load(src, mode):
    fn = os.path.join(OUT, 'cbody_%s_%s%s.json' % (src.replace(':', '_'), mode, ('' if OFFS == [0.015] else '_traj') + ('_lm' if LM else '')))
    if os.path.exists(fn) and not src.startswith(('ours', 'lines')): return json.load(open(fn))
    R = measure(src, mode); json.dump(R, open(fn, 'w')); return R


if __name__ == '__main__':
    srcs = [('gt', 'speech'), ('gt', 'sung'), ('nus', 'sung')] + [(a, 'sung') for a in sys.argv[1:]]
    S = {'%s %s' % s: load(*s) for s in srcs}
    med = lambda R, k, j: float(np.nanmedian(np.array(R[k])[:, j])) if k in R and len(R[k]) >= 5 else np.nan
    print('dF2 / dF3 (Hz) at the vowel edge re its middle; n per source')
    print('%-14s' % '' + ''.join('%-24s' % k for k in S))
    for c in CONS:
        for side in ('VC', 'CV'):
            for cls in ('front', 'back', 'mid'):
                k = '%s %s %s' % (c, side, cls)
                if not any(k in R and len(R[k]) >= 5 for R in S.values()): continue
                print('%-14s' % k + ''.join('%-24s' % ('%+5.0f / %+5.0f (%d)' % (med(R, k, 0), med(R, k, 1), len(R.get(k, []))) if k in R and len(R[k]) >= 5 else '-') for R in S.values()))
