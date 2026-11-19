"""D25: does the fold oscillate at a given prephonatory rest area? A held 'ah' (0.6 s, 130 Hz), the rest area fixed;
lung 5.7 cmH2O. Reports the glottal area swing (max - min) over the last 0.3 s and the mean flow.
Published: phonation holds to rest half-gaps ~0.05-0.1 cm at a few cmH2O (Titze 1988; Chan, Titze & Titze 1997)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import v2, score as SC, lyrics as LY
art = SC.build(LY.parse('ah', [(48, 0.8)]), v2.CPS); cps = v2.CPS
nf = len(art['lens']); N = int(nf / cps * v2.FS); areas = np.asarray(art['aopen'], float)
f0 = np.full(nf, 130.81)
for a0 in [float(a) for a in sys.argv[1:]]:
    ad = 1 - (a0 - v2.A_ADD) / (v2.A_ABD - v2.A_ADD) * (1 - v2.H_ADD)
    addu = np.full(nf, ad)
    y, ug, ag = v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), addu, SC.pitch_command(f0, areas, art['lens'], cps), np.full(N, 5.7 * 980))
    w = slice(N // 2, int(N * 0.85))
    print('rest area %.3f cm2 (half-gap %.3f cm): area swing %.3f  min %.3f  flow %4.0f' % (a0, a0 / 2 / v2.LG, ag[w].max() - ag[w].min(), ag[w].min(), ug[w].mean()), flush=True)
