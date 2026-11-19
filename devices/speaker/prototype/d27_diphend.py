"""D27: diphthong ends measured where no coda pulls them: word-final ow ey ay oy aw (open syllables: go, day, my, boy, now
...), men, voice F0 <= 180 Hz, F1-F3 at 75 % (90 % sits in the release into silence / the next word). The d23 / d27 ends
were at 90 % of every token, most with a coda (mostly alveolar: raises F2; "home" ow ends at 840, ours at 1110).
-> runs/d27/diph_open.json"""
import os, sys, json, collections
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs
VS = ('ow', 'ey', 'ay', 'oy', 'aw')
I = json.load(open(refs.INDEX)); bag = collections.defaultdict(list)
for w, L in I.items():
    for t in L:
        if t['sex'] != 'M' or not t['phones'] or t['phones'][-1][2] not in VS: continue
        a, b, p = t['phones'][-1]
        mode = 'sung' if t['src'] in ('nus', 'gts') else 'spoken'
        if b - a >= 0.1 and len(bag[(p, mode)]) < 80: bag[(p, mode)].append((t, a, b))
out = {}
for (v, mode), L in sorted(bag.items()):
    R = []
    for t, a, b in L:
        tt = dict(t); tt['a'], tt['b'] = a, b
        try:
            x, sr, t0 = refs.load(tt, pad=0.03)
            if np.ndim(x) > 1: x = np.mean(x, 1)
            s = parselmouth.Sound(np.asarray(x, float), sr)
            f0 = s.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']
            if not (f0 > 0).any() or np.median(f0[f0 > 0]) > 180: continue
            F = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
            R.append([[F.get_value_at_time(k, a + q * (b - a) - t0) for k in (1, 2, 3)] for q in (0.25, 0.5, 0.75)])
        except Exception:
            pass
    if len(R) >= 6:
        m = np.nanmedian(np.array(R, float), 0)
        out['%s|%s' % (v, mode)] = dict(n=len(R), F25=np.round(m[0]).tolist(), F50=np.round(m[1]).tolist(), F75=np.round(m[2]).tolist())
        print(v, mode, out['%s|%s' % (v, mode)], flush=True)
json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd27', 'diph_open.json'), 'w'), indent=1)
