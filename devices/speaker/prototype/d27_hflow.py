import sys; sys.path.insert(0,'.')
import numpy as np, v2, score as SC, lyrics as LY
art = SC.build(LY.parse('a home', [(50, .6), (50, .9)]), v2.CPS); cps = v2.CPS
nf = len(art['lens']); f0 = np.full(nf, 146.8); N = int(nf / cps * v2.FS)
areas = np.asarray(art['aopen'], float); Pl = SC.breath(f0, cps, N)
y, ug, ag = v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), SC.pitch_command(f0, areas, art['lens'], cps), Pl, teeth=art['teeth'])
e = [q for q in art['events'] if q[1] == 'hh'][0]; print('h', e[2:4])
for t in np.arange(e[2] - 0.04, e[3] + 0.05, 0.015):
    n = int(t * v2.FS); w = slice(n - 300, n + 300)
    print('%+4.0f ms  addu %.2f  glottal area mean %.3f  flow mean %4.0f max %4.0f  lung %.1f' % ((t - e[2]) * 1000, art['addu'][int(t * cps)], ag[w].mean(), ug[w].mean(), ug[w].max(), Pl[n] / 980))
