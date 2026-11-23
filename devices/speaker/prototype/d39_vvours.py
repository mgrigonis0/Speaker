"""d39: d38_vvours with a tag (VV_TAG) and a phrase cap (VV_MAXP): the V1->V2 F2 share, ours vs his, token-matched.
timing, his pitch) and on his own cut of the same phrases, so the comparison is token for token."""
import os, sys, json, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_bench as HB, parselmouth, v2
from scipy.io import wavfile
V = set('aa ae ah ao aw ax ay eh er ey ih iy ow oy uh uw'.split())
CL = {'b': 'stop', 'd': 'stop', 'g': 'stop', 'p': 'stop', 't': 'stop', 'k': 'stop', 'm': 'nasal', 'n': 'nasal',
      's': 'fric', 'z': 'fric', 'f': 'fric', 'v': 'fric', 'sh': 'fric'}
NAMES = ['KENN_sing_04', 'SAMF_sing_01', 'ZHIY_sing_02', 'JLEE_sing_05', 'VKOW_sing_05', 'JTAN_sing_07', 'ADIZ_sing_01', 'MCUR_sing_04', 'NJAT_sing_07', 'PMAR_sing_05', 'KENN_sing_10', 'SAMF_sing_09', 'ZHIY_sing_03', 'JLEE_sing_08']
REN = HB.REN
TAG = os.environ.get('VV_TAG', 'd38')
MAXP = int(os.environ.get('VV_MAXP', '10'))
def measure(wav, seg, off, out):
    sr, x = wavfile.read(wav); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
    fm = parselmouth.Sound(x, sr).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    def f2(a, b):
        v = [fm.get_value_at_time(2, t + off) for t in np.arange(a, b, 0.005)]; v = [q for q in v if q == q]
        return np.median(v) if len(v) >= 2 else None
    for i in range(1, len(seg) - 1):
        a1, b1, v1 = seg[i - 1]; ac, bc, c = seg[i]; a2, b2, v2_ = seg[i + 1]
        if v1 not in V or v2_ not in V or c not in CL or b1 - a1 < 0.12 or b2 - a2 < 0.12: continue
        P1 = f2(a1 + 0.4 * (b1 - a1), a1 + 0.6 * (b1 - a1)); P2 = f2(a2 + 0.4 * (b2 - a2), a2 + 0.6 * (b2 - a2))
        E1 = f2(b1 - 0.02, b1); E2 = f2(a2, a2 + 0.02); E2b = f2(a2 + 0.04, a2 + 0.06)
        if None in (P1, P2, E1, E2, E2b): continue
        out.append((CL[c], (a1, c), P2 - P1, (E1 - P1) / (P2 - P1) if abs(P2 - P1) >= 300 else None,
                    (E2 - P1) / (P2 - P1) if abs(P2 - P1) >= 300 else None, (E2b - P1) / (P2 - P1) if abs(P2 - P1) >= 300 else None))
ours, his = [], []
for nm in NAMES:
    for idx in range(len(HB.phrases(nm))):
        if idx >= MAXP: break
        fn = 'hb_%s_p%02d_%s' % (nm, idx, TAG)
        if not os.path.exists(os.path.join(REN, fn + '.wav')):
            try: HB.render(nm, idx, tag=TAG)
            except Exception as e: print('skip', nm, idx, e); continue
        J = json.load(open(os.path.join(REN, fn + '.json'))); seg = [tuple(s) for s in J['seg']]; off = J['off']
        measure(os.path.join(REN, fn + '.wav'), seg, off, ours)
        measure(os.path.join(REN, 'hb_%s_p%02d_man.wav' % (nm, idx)), seg, off, his)
# token-matched: keep tokens where the man's F2 change >= 300 Hz
key_his = {r[1]: r for r in his if r[3] is not None}
for cl in ('stop', 'fric', 'nasal'):
    pairs = [(key_his[r[1]], r) for r in ours if r[1] in key_his and r[0] == cl]
    if len(pairs) < 5: continue
    def sh(rr, j):
        return [(q[j] if q[j] is not None else np.nan) for q in rr]
    H = np.array([[p[0][3], p[0][4], p[0][5]] for p in pairs], float)
    O = np.array([[(p[1][3] if p[1][3] is not None else np.nan), (p[1][4] if p[1][4] is not None else np.nan),
                   (p[1][5] if p[1][5] is not None else np.nan)] for p in pairs], float)
    print(f'{cl:5s} n {len(pairs):3d} | his: at C start {np.nanmedian(H[:,0]):5.2f}  V2 onset {np.nanmedian(H[:,1]):5.2f}  +50ms {np.nanmedian(H[:,2]):5.2f}'
          f' | ours (where our own change >= 300 Hz, n {np.sum(~np.isnan(O[:,1]))}): at C start {np.nanmedian(O[:,0]):5.2f}  V2 onset {np.nanmedian(O[:,1]):5.2f}  +50ms {np.nanmedian(O[:,2]):5.2f}')
