"""S1 pass tests for the physical acoustic core (phys_tract.py) against published measurements.
Writes ../renders/s1_tests.json. Pass criteria fixed in research/notes/engine-architecture.md (S1)."""
import os, sys, json, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_tract as P

res = {}
cache = pickle.load(open(os.path.join(HERE, 'out', 'shape_cache2.pkl'), 'rb'))
shapes = {(k[0], k[1]): v[0] for k, v in cache.items()}
MALE_LEN = 43 * 0.397; FEM_LEN = 36 * 0.397


def vowel(F, n=43):
    return shapes[(F, n)]


# T1 numerics
arr, k = P.build_voice([3, 3], 17.5, sub=False, glottis=False, piriform=False, ventricle=False, nose=False)
f, H = P.transfer(arr, k, walls=False)
res['T1_uniform_17.5cm_no_walls'] = dict(peaks=P.peaks(f, H, 100, 4000),
                                         expected='~477/1430/2385/3340 Hz (quarter-wave + 0.85a end correction)')

# T2 closed lips, walls on: lowest resonance 150-200 Hz, bandwidth 75-100 Hz (Fant 1972; Fujimura & Lindqvist 1971)
for F, n, L, lab in (((640, 1190, 2390), 43, MALE_LEN, 'male AH'), ((749, 1392, 2772), 36, FEM_LEN, 'female AH')):
    arr, k = P.build_voice(vowel(F, n), L, sub=False, glottis=False, nose=False, lips_open=False)
    f, H = P.transfer(arr, k, rec='p')
    res[f'T2_closed_lips_{lab}'] = dict(peaks=P.peaks(f, H, 60, 1500, 2), target='lowest 150-200 Hz, BW 75-100 Hz')

# T3 closed-glottis bandwidths, all vowels, walls + viscous + radiation + piriform + ventricle, velum closed
T3 = {}
for (F, n), A in sorted(shapes.items(), key=lambda z: (z[0][1], z[0][0])):
    L = MALE_LEN if n == 43 else FEM_LEN
    arr, k = P.build_voice(A, L, sex='male' if n == 43 else 'female', sub=False, glottis=False, nose=False)
    f, H = P.transfer(arr, k)
    T3[f"{'male' if n == 43 else 'female'} {F}"] = P.peaks(f, H, 100, 5000, 4)
res['T3_closed_glottis_vowels'] = T3
b1 = [v[0][1] for v in T3.values()]; b2 = [v[1][1] for v in T3.values()]
res['T3_summary'] = dict(F1_bw_median=float(np.median(b1)), F1_bw_range=[min(b1), max(b1)],
                         F2_bw_median=float(np.median(b2)), F2_bw_range=[min(b2), max(b2)],
                         target='F1 35-90 Hz (35 semi-open, ~70 close vowels, male), F2 50-90 Hz')

# T4 open glottis: F1 rises (up to ~13 %) and widens (Birkholz 2019; Barney et al.)
T4 = {}
for F in ((640, 1190, 2390), (500, 1500, 2500), (380, 2050, 2650)):
    row = {}
    for ag in (0.0, 0.05, 0.1, 0.2):
        arr, k = P.build_voice(vowel(F), MALE_LEN, sub=True, glottis=True, nose=False)
        f, H = P.transfer(arr, k, Ag=ag)
        row[ag] = P.peaks(f, H, 100, 3000, 3)
    T4[str(F)] = row
res['T4_open_glottis_male'] = T4

# T5 subglottal resonances: wall identified on male, tested on female
fit = P.fit_subglottal_wall()
T5 = {'fit_male': dict(wall_m=round(float(fit[1]), 3), Sg=fit[2]),
      'male': P.subglottal_resonances('male', fit[1]), 'female_validation': P.subglottal_resonances('female', fit[1])}
res['T5_subglottal'] = T5
res['T5_target'] = 'male Sg1 554+-42, Sg2 1327+-77, Sg3 2179+-126; female 660+-47, 1513+-69, 2426+-101 (Lulich 2012)'

# T6 nasal coupling on /a/: F1 attenuated, extra pole-zero pairs (Sundberg 2007; Dang & Honda)
T6 = {}
for vp in (0.0, 0.2, 0.5, 1.0):
    arr, k = P.build_voice(vowel((640, 1190, 2390)), MALE_LEN, sub=False, glottis=False, nose=True, vp_area=vp)
    f, H = P.transfer(arr, k)
    T6[vp] = dict(peaks=P.peaks(f, H, 100, 3000, 6), dips=P.dips(f, H, 100, 3000))
res['T6_nasal_coupling_male_AH'] = T6

# T7 side-branch zeros: piriform 4-5 kHz (Dang & Honda 1997); ventricle ~3 kHz region (Honda et al.)
T7 = {}
for lab, kw in (('none', dict(piriform=False)), ('piriform', dict(piriform=True))):
    arr, k = P.build_voice(vowel((640, 1190, 2390)), MALE_LEN, sub=False, glottis=False, nose=False, **kw)
    f, H = P.transfer(arr, k)
    T7[lab] = dict(peaks=P.peaks(f, H, 2000, 6500, 6), dips=P.dips(f, H, 2000, 6500))
res['T7_side_branches_male_AH'] = T7

json.dump(res, open(os.path.join(HERE, '..', 'renders', 's1_tests.json'), 'w'), indent=1, default=str)
for kk, v in res.items():
    if kk == 'T3_closed_glottis_vowels':
        for vv, pk in v.items():
            print('   T3', vv, pk)
    else:
        print(kk, json.dumps(v, default=str)[:600])
