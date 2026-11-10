"""Stage A: which singer loop hunts on the new tract? Loud vowel phrase (10 cmH2O) with one loop off at a time:
  full | no_reflex (feedback=False) | no_loudness (loudness=False) | no_comp (compensate=False)
Per note: median cents over the middle 60 % and the within-note swing (p90 - p10 of cents, 10 ms frames).
Usage (from prototype/): python3 sa_tune_split.py <variant>"""
import sys, json; sys.path.insert(0, '.')
import numpy as np, singer as S, gate as GT
v = sys.argv[1]
kw = dict(full={}, no_reflex=dict(feedback=False), no_loudness=dict(loudness=False), no_comp=dict(compensate=False))[v]
y, log = S.sing(GT.PHRASE, P0=10.0, **kw)
h = log['heard']; t = log['target']; cps = S.CPS; out = []
t0 = 0.0
for m, d, vw in GT.PHRASE:
    i0, i1 = int((t0 + 0.2 * d) * cps), int((t0 + 0.8 * d) * cps); e = 1200 * np.log2(h[i0:i1] / t[i0:i1])
    out.append((round(float(np.nanmedian(e)), 1), round(float(np.nanpercentile(e, 90) - np.nanpercentile(e, 10)), 1))); t0 += d
print(v, 'per note (median cents, swing p90-p10):', out, flush=True)
json.dump(dict(variant=v, notes=out), open(f'../renders/sa_tune_split_{v}.json', 'w'))
