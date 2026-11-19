import sys; sys.path.insert(0,'.')
import numpy as np, v2, score as SC, lyrics as LY, lines as LN
text, notes = LN.LINES['moon']; art = SC.build(LY.parse(text, notes), v2.CPS); cps = v2.CPS
b = [t for t, p in art['releases'] if p == 'k'][0]
nf = len(art['lens']); f0 = np.zeros(nf); t = 0.0; tt = np.arange(nf) / cps
for m, d in art['notes']: f0[tt >= t] = 440.0 * 2 ** ((m - 69) / 12); t += d
N = int(nf / cps * v2.FS); areas = np.asarray(art['aopen'], float); Pl = SC.breath(f0, cps, N)
hv = [(a, c) for k_, ph, a, c, p in art['events'] if c > a and ph in ('b','d','g','v','dh','z','zh','jh')]
y, ug, ag = v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), SC.pitch_command(f0, areas, art['lens'], cps), Pl, teeth=art['teeth'], holds=hv, releases=art['releases'])
ad = np.interp(np.arange(N) / v2.FS, tt, np.asarray(art['addu'])); a0 = (v2.A_ADD + (1 - ad) / (1 - v2.H_ADD) * (v2.A_ABD - v2.A_ADD)) * v2.FOLD_L
print('A_ADD %.3f A_ABD %.2f FOLD_L %.2f  lung %.1f cmH2O' % (v2.A_ADD, v2.A_ABD, v2.FOLD_L, Pl[int(b * v2.FS)] / 980))
for ms in range(20, 101, 5):
    n = int((b + ms / 1000) * v2.FS); w = slice(n - int(0.0025 * v2.FS), n + int(0.0025 * v2.FS))
    print('%+4d ms  rest area %.3f  min area %.3f (mean %.3f)  flow mean %5.0f max %5.0f' % (ms, a0[n], ag[w].min(), ag[w].mean(), ug[w].mean(), ug[w].max()))
