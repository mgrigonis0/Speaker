import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, parselmouth, cfg, v2, score as S, g_vowels as GV
T = S.targets(); D = json.load(open('/home/claude/speaker/devices/speaker/renders/g_shape_d32.json'))
def held(x, ncell=47):
    F, a, seg = GV.formants(T['A'], np.asarray(x), T['R']); a = np.asarray(a); seg = np.asarray(seg, float)
    if seg.size != a.size: seg = np.full(a.size, float(np.sum(seg)) / a.size)
    L = seg.sum(); edges = np.r_[0, np.cumsum(seg)]; u = (np.arange(ncell) + 0.5) * L / ncell
    A = a[np.minimum(np.searchsorted(edges, u) - 1, a.size - 1)]
    cps = v2.CPS; nf = int(0.6 * cps); N = int(nf / cps * v2.FS)
    y, ug, ag = v2.synth(np.repeat(A[None], nf, 0), np.full(nf, L), np.zeros(nf), np.ones(nf), np.full(nf, 130.0), v2.lung(N, 5.7))
    s = np.asarray(y, float)[int(0.3 * 44100):]
    Fb = parselmouth.Sound(s, 44100).to_formant_burg(max_number_of_formants=5, maximum_formant=5000)
    return F[:3], [np.nanmedian([Fb.get_value_at_time(k, t) for t in np.arange(0.05, 0.25, 0.01)]) for k in (1, 2, 3)]
KEYS = sys.argv[1:] or None
for name, x in ([(k, D[k]['x']) for k in KEYS] if KEYS else None) or (('uu (default)', T['uu']), ('uu_s0.3', D['uu_s0.3']['x']), ('w default', T['w']), ('w_s30', D['w_s30']['x'])):
    st, en = held(x); print('%-13s static %s  engine %s' % (name, np.round(st).astype(int), np.round(en).astype(int)))
