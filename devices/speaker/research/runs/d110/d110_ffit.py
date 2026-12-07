"""d110: her "row" o (ow0n -> ow1n) had the man's posture scaled into her anatomy: F2 1219-1416 Hz, where women's /o/ is
about 1035 (Hillenbrand et al. 1995 women o 555 / 1035, men 497 / 910). Fitted IN HER ANATOMY (d37_ffit: her scaling,
the posture prior, the physical limits) to his tube formants x the women / men ratios for o (1.117 / 1.137), like her
other vowels (d84 / d97). -> fem_vowels_d110.json = fem_vowels_d97.json + her own ow0n / ow1n (for SPEAKER_FEMV84).
    python3 -I d110_ffit.py"""
import os, sys, json
import numpy as np
PROTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO)
os.environ['V2_BODY'] = 'female'; cwd = os.getcwd(); os.chdir(PROTO)
import cfg, g_vowels as GV
GV.FEM['y'] = float(os.environ.get('V2_FEM_Y', GV.FEM['y']))
import d37_ffit as F37
RAT = np.array([555 / 497, 1035 / 910])
base = json.load(open(os.path.join(PROTO, 'fem_vowels_d97.json'))); out = dict(base)
A, R = F37.A, F37.R
for k in ('ow0n', 'ow1n'):
    x0 = np.array(F37.T_[k], float)
    Fm, *_ = GV.formants(A, x0, R)                 # his tube formants (his anatomy)
    tgt = np.array(Fm[:2]) * RAT
    if os.environ.get('D110_SUNG'): tgt = np.array({'ow0n': (560., 966.), 'ow1n': (460., 930.)}[k])   # sung o: the real men's sung o (480 / 850, d110) x the women / men ratios
    Fh0, *_ = F37.F_of(x0)                         # his posture in her anatomy
    x = F37.fit(x0.copy(), tgt); Fh, *_ = F37.F_of(x)
    out[k] = dict(x=np.round(x, 4).tolist(), F=np.round(Fh[:3]).tolist(), target=np.round(tgt).tolist(), F_his_scaled=np.round(Fh0[:3]).tolist())
    print(k, 'his', np.round(Fm[:2]), 'target', np.round(tgt), 'his posture in her', np.round(Fh0[:3]), '-> hers', np.round(Fh[:3]), flush=True)
os.chdir(cwd); json.dump(out, open(os.path.join(PROTO, 'fem_vowels_d110%s.json' % ('o' if os.environ.get('D110_SUNG') else '')), 'w'), indent=1)
