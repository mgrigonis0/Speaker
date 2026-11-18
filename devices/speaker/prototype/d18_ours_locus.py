"""D18: our plan's F2 locus equations (atlas a-C-a plans in 5 vowel contexts; F2 of the plan's shape by the frequency
model, at 10 ms after the hold and at the vowel's middle), against the men's (d18_locus). python3 d18_ours_locus.py"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import atlas as AT, score as SC, human_bench as HB, v2, nose_tf as NT
MEN = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd18', 'locus_men.json')))
GRP = dict(dh='dental', d='alveolar_stop', n='alveolar_nasal', s='alveolar_fric', l='lateral', b='labial', g='velar')
def f2(a, L, vp):
    H = NT.solve(np.maximum(a, v2.FLOOR), L, vp, NT.nose_default())[0]; pk = NT.peaks(H, 150, 4000)[0]
    return pk[1] if len(pk) > 1 else np.nan
res = {}
for c, g in GRP.items():
    X, Y = [], []
    for v in ('aa', 'ae', 'eh', 'ih', 'iy', 'uw'):
        seg = AT.vcv(v, c, 0.12); real = SC.timeline; SC.timeline = lambda s, P0=5.7: HB.timeline_from(seg)
        try: art = SC.build([], v2.CPS)
        finally: SC.timeline = real
        A = np.array(art['aopen'], float); Ls = np.asarray(art['lens']); vp = np.asarray(art['vp']); off = HB.LEAD - seg[0][0]
        ir = int((off + seg[1][1] + 0.010) * v2.CPS); im = int((off + 0.5 * (seg[2][0] + seg[2][1])) * v2.CPS)
        X.append(f2(A[im], Ls[im], vp[im])); Y.append(f2(A[ir], Ls[ir], vp[ir]))
    X, Y = np.array(X), np.array(Y); ok = np.isfinite(X) & np.isfinite(Y); k, b = np.polyfit(X[ok], Y[ok], 1)
    m = MEN[g]; on_men = m['slope'] * X + m['intercept']
    res[c] = dict(slope=round(float(k), 2), intercept=round(float(b)), onset_err_hz=round(float(np.nanmedian(np.abs(Y - on_men)))))
    print('%-3s ours: onset = %.2f vowel + %4.0f | men %.2f / %4.0f | median |onset - men equation| %4.0f Hz' % (c, k, b, m['slope'], m['intercept'], res[c]['onset_err_hz']), flush=True)
tag = sys.argv[1] if len(sys.argv) > 1 else 'now'
json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd18', 'locus_ours_%s.json' % tag), 'w'), indent=1)
