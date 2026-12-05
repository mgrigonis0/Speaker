"""d78: VocalSet (CC BY 4.0) women and men through d78_measure: long tones, scales, arpeggios, techniques straight +
vibrato, vowels a e i o u. maxf 5500 Hz for women, 5000 for men (Praat's usual). -> d78_singers.json
{singer: {vowel: {midi: [F1, F2, F3, H1H2, H1A3, CPP, frames]}}} (several takes on one semitone: frame-weighted median)"""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d78_measure as MS
from scipy.io import wavfile
root = os.path.join(sys.argv[1], 'data_by_singer'); out = {}
for s in sorted(os.listdir(root)):
    mx = 5500.0 if s.startswith('female') else 5000.0; acc = {}
    for kind in ('long_tones', 'scales', 'arpeggios'):
        for tech in ('straight', 'vibrato'):
            d = os.path.join(root, s, kind, tech)
            if not os.path.isdir(d): continue
            for f in sorted(os.listdir(d)):
                m = re.search(r'_([aeiou])\.wav$', f)
                if not m: continue
                sr, x = wavfile.read(os.path.join(d, f)); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
                for mi, v in MS.measure(x, sr, mx).items():
                    acc.setdefault(m.group(1), {}).setdefault(mi, []).append(v)
    out[s] = {}
    for v, D in acc.items():
        out[s][v] = {}
        for mi, L in D.items():
            L = np.array(L, float); w = np.maximum(1, (L[:, -1] / 8).astype(int))
            out[s][v][str(mi)] = [float(np.round(np.nanmedian(np.repeat(L[:, j], w)), 2)) for j in range(6)] + [int(L[:, -1].sum())]
    print(s, {v: len(out[s][v]) for v in out[s]}, flush=True)
json.dump(out, open(os.path.join(HERE, 'd78_singers.json'), 'w'))
