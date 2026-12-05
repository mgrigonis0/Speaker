"""d79: d78_model.py with a vowel list (argv 3): held vowels through d78_measure, in this process's environment.
notes, in this process's environment (e.g. V2_BODY=female). -> one JSON line {vowel: {midi: [...]}}
    V2_BODY=female python3 -I d78_model.py 55,60,65,70,75 [maxf]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd78')); sys.path.insert(0, os.path.join(HERE, '..', 'd74'))
import numpy as np
import d74_model as M
import d78_measure as MS
M.set_vowel_map({'a': 'aa', 'e': 'eh', 'i': 'ii', 'o': 'oo', 'u': 'uu'})
mids = [int(v) for v in sys.argv[1].split(',')]; mx = float(sys.argv[2]) if len(sys.argv) > 2 else 5000.0
out = {}
for v in (sys.argv[3] if len(sys.argv) > 3 else 'aeiou'):
    for m in mids:
        y, sr = M.sing(v, m)
        r = MS.measure(y, sr, mx)
        if r:
            k = max(r, key=lambda q: r[q][-1]); out.setdefault(v, {})[str(m)] = r[k] + [k]
print(json.dumps(out))
