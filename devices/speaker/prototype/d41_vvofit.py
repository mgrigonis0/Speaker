"""d41: fit SPEAKER_VVO (the vowel-to-vowel move's duration, centred on the onset consonant) through the engine to the NUS
men's join times, stops / nasals / fricatives (d41_trans.py medians: VC before the consonant 124 / 106 / 103, CV after
70 / 77 / 74 ms). Render the 22 lines (today's settings + SPEAKER_NVN 2 + SPEAKER_VVO T), measure, and pick T by the
mean log error over those six; T over a grid, then refined by one secant step. -> research/runs/d41/vvofit.json"""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d41_skinfit as SK
NUS = SK.NUS; KEYS = ['vc_stop', 'vc_nasal', 'vc_fric', 'cv_stop', 'cv_nasal', 'cv_fric']
os.environ['SPEAKER_NVN'] = '2'
res = []
def run(T):
    os.environ['SPEAKER_VVO'] = str(T); tag = 'VVO%d' % int(round(T * 1000))
    SK.render(tag, {}); m = SK.measure(tag, {})
    e = float(np.mean([np.log(max(m[k][2], 5) / NUS[k][2]) ** 2 for k in KEYS if k in m]))
    res.append(dict(T=T, err=e, meas={k: m[k][2] for k in KEYS if k in m}))
    json.dump(res, open(os.path.join(SK.OUT, 'vvofit.json'), 'w'), indent=1)
    print('T %.2f err %.3f ' % (T, e) + ' '.join('%s %.0f/%.0f' % (k, m[k][2], NUS[k][2]) for k in KEYS if k in m), flush=True)
    return e
for T in [float(v) for v in sys.argv[1:]] or [0.4, 0.6, 0.8]:
    run(T)
