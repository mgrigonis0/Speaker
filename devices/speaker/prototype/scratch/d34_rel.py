import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, cfg, lyrics as LY, score as SC, v2, d27_bench as B
v2.TRACE = 1
word = sys.argv[1] if len(sys.argv) > 1 else 'coat'
sy = LY.parse(word, B.notes_for(word) if word in getattr(B, 'WORDS', [word]) else [(50, 0.8)]); art = SC.build(sy, v2.CPS); nf = len(art['lens']); cps = v2.CPS
f0 = np.zeros(nf); t = 0.0; tt = np.arange(nf) / cps
for m, d in art['notes']: f0[tt >= t] = 440.0 * 2 ** ((m - 69) / 12); t += d
N = int(nf / cps * v2.FS); Pl = SC.breath(f0, cps, N)
y, ug, ag = v2.synth(np.asarray(art['aopen'], float), np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f0, Pl, teeth=art['teeth'])
y = np.asarray(y, float); tr = np.asarray(v2.LAST_TRACE); sr = 44100; rt = len(tr) / (len(y) / sr); ru = len(ug) / (len(y) / sr)
st = [e for e in art['events'] if e[0] == 'stop'][0]; print(word, 'stop', st[1], '%.3f-%.3f' % (st[2], st[3]))
A = np.asarray(art['aopen']); ad = np.asarray(art['addu'])
for t0 in np.arange(st[3] - 0.004, st[3] + 0.03, 0.002):
    q = tr[int(t0 * rt):int((t0 + 0.002) * rt)]; i0 = int(t0 * ru); i1 = int((t0 + 0.002) * ru)
    lv = 10 * np.log10(np.mean(y[int(t0 * sr):int((t0 + 0.002) * sr)] ** 2) + 1e-20)
    print('%.3f plan amin %.3f addu %.2f | engine amin %.3f v %5.0f cm/s drop %6.0f dyn | glottal flow %4.0f | out %.1f dB' % (t0, A[int(t0 * cps)][4:].min(), ad[int(t0 * cps)], q[:, 0].mean(), q[:, 1].mean(), q[:, 4].mean(), np.mean(ug[i0:i1]), lv))
