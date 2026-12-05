"""d87: her u refitted with her lips no more closed than the man's u (lip height >= his 0.559): d84's fit reached the
women's low F2 by nearly closing the lips (0.11 cm^2 vs his 0.64), which d86's ratio 1.0 then left closed ("who knew
becomes very unpronounced"). F2 must come from rounding / protrusion and the tongue instead (one brain: the lip skill is
his). Other vowels kept from d84. Engine correction as d84 (3 passes).   python3 -I d87_ufit.py [lip floor 0.559] [start protrusion] -> d87_vowels.json"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'd84'))
import d84_vfit as F            # sets V2_BODY=female, imports d37_ffit, d83
F37 = F.F37; GV = F37.GV
LO = float(sys.argv[1]) if len(sys.argv) > 1 else 0.559; PR = float(sys.argv[2]) if len(sys.argv) > 2 else None
GV.LIP_H = (LO, GV.LIP_H[1])
tgt = np.exp(F.D83.women(F.D83.FIT)['u'][0][:2]); tube = tgt.copy()
res = json.load(open(os.path.join(HERE, '..', 'd84', 'd84_vowels.json'))); path = os.path.join(HERE, 'd87_vowels.json')
for p in range(3):
    x0 = np.array(F37.T_['uu'], float)
    if PR is not None: x0[8] = PR; x0[7] = max(x0[7], LO)
    x = F37.fit(x0, tube); Fq, a, seg = F37.F_of(x)
    res['uu'] = dict(x=x.tolist(), F_tube=[float(f) for f in Fq[:3]], target_women=tgt.tolist(), target_tube=tube.tolist())
    json.dump(res, open(path, 'w'), indent=1)
    m = F.measured(path)['u']; res['uu']['measured'] = m; json.dump(res, open(path, 'w'), indent=1)
    tube = tube * np.exp(-np.log(np.array(m[:2]) / tgt))
    print('pass', p, 'u', [round(q) for q in m[:3]], 'women', np.round(tgt).tolist(), 'lip_h %.3f prot %.3f' % (x[7], x[8]), flush=True)
