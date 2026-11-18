"""D19: coronal locus bodies refitted on F1 and F2. d18 fitted each body on F2 alone (the locus) and the fit raised the
tongue (F1 at release ~205 Hz): with 48 % of it in "the" the onset turned [i]-like ("thE", user 16:17). Now: per group,
the body whose 1 - slope blend with the schwa ('ax', the context of the men's onsets below) gives, at a 0.2 cm² opening
(our plan ~10 ms after a coronal's hold), the NUS men's F1 and F2 at +5 ms of a following 'ah' (measured here).
Posture prior as the vowel fits. Overwrites g_cons.json 'locus_body'.
    python3 d19_body.py"""
import os, sys, glob, json
import numpy as np, parselmouth
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT, g_tract as GTR, g_vowels as GV, g_cons as GC
REP = dict(dental=('dh', ('dh', 'th')), alveolar_stop=('d', ('d', 't')), alveolar_nasal=('n', ('n',)), alveolar_fric=('s', ('s', 'z')), lateral=('l', ('l',)))
def onsets(phs):
    r = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        seg = HB.labels(name); snd = None
        for i in range(len(seg) - 1):
            if seg[i][2] in phs and seg[i + 1][2] == 'ah' and seg[i + 1][1] - seg[i + 1][0] > 0.06:
                a, b, _ = seg[i + 1]
                if snd is None: snd = parselmouth.Sound(os.path.join(HB.NUS_WAV, name + '.wav'))
                F = snd.extract_part(a - 0.05, b).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
                r.append([F.get_value_at_time(1, 0.055), F.get_value_at_time(2, 0.055)])
    return np.nanmedian(np.array(r), 0), len(r)
if __name__ == '__main__':
    L = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd18', 'locus_men.json')))
    A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
    M = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels_more.json')))
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    x0 = np.array(M['ax']['x'], float); C = json.load(open(GC.OUT)); out = {}; GC.LOCUS = False
    for grp, (cons, phs) in REP.items():
        (t1, t2), n = onsets(phs); w = 1 - L[grp]['slope']
        keep = GC.PLACE[cons]; GC.PLACE[cons] = (keep[0], GC.gap_oral(0.2))
        def onset(body):
            x = x0.copy(); x[0:3] = x0[0:3] + w * (body - x0[0:3]); y = GC.target(cons, x); F, a, seg = GV.formants(A, y, R); return F, y
        def cost(body):
            F, y = onset(body); d = y[:7] - mu
            return ((F[0] - t1) / t1 * 100) ** 2 + ((F[1] - t2) / t2 * 100) ** 2 + 0.5 * float(d @ Ci @ d) / 4.0
        best = None
        for s in (x0[0:3], np.array(G['e']['x'])[0:3], np.array(G['a']['x'])[0:3]):
            r = minimize(cost, s, method='Nelder-Mead', options=dict(maxiter=500, xatol=1e-3, fatol=1e-3))
            if best is None or r.fun < best.fun: best = r
        F, y = onset(best.x); F0, _ = onset(x0[0:3]); GC.PLACE[cons] = keep
        out[grp] = dict(body=best.x.round(4).tolist(), onset_F=np.round(F[:2]).tolist(), men_onset=[round(float(t1)), round(float(t2))],
                        n=n, weight=round(w, 3), locus=L[grp]['locus'])
        print('%-15s men onset before ah (n %3d) F1 %4.0f F2 %4.0f | schwa body %4.0f / %4.0f -> fitted %4.0f / %4.0f' %
              (grp, n, t1, t2, F0[0], F0[1], F[0], F[1]), flush=True)
    C['locus_body'] = out; json.dump(C, open(GC.OUT, 'w'), indent=1)
