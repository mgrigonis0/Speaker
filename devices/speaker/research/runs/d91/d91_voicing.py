"""d91: voicing through voiced stops (b d g) in her body vs the man's, same line (female run; the bench heard
"but a dream" as "perp a brim"). For each voiced closure (the plan's events): the share of the closure with
voicing (Praat pitch present) and the low-band level (50-500 Hz) re the vowel before, ours.
    V2_BODY=female python3 -I d91_voicing.py SHIFT   (SHIFT semitones added to the notes)"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); os.chdir(PROTO)
import cfg, line_probe as LP, parselmouth
LINES = [("life is but a dream", [(67, .5), (65, .3), (64, .5), (62, .3), (60, 1.1)]),
         ("row row row your boat", [(60, .9), (60, .8), (60, .55), (62, .22), (64, .5)]),
         ("gently down the stream", [(64, .42), (62, .31), (64, .58), (65, .31), (67, 1.4)]),
         ("a good bad dog", [(64, .4), (62, .5), (64, .5), (60, 1.0)])]
sh = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0; out = []
for text, notes in LINES:
    y, fs, art = LP.render_ours(text, [(m + sh, d) for m, d in notes]); y = np.nan_to_num(np.asarray(y, float))
    s = parselmouth.Sound(y / (np.abs(y).max() + 1e-12), float(fs)); p = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=900)
    f0 = p.selected_array['frequency']; tp = p.xs()
    for e in art['events']:
        ph, a, b = e[1], e[2], e[3]
        if ph in ('b', 'd', 'g') and b - a > 0.02:
            m = (tp >= a) & (tp <= b); out.append((text, ph, round(b - a, 3), float(np.mean(f0[m] > 0)) if m.any() else None))
for r in out: print(r)
print('mean voiced share %.2f' % np.mean([r[3] for r in out if r[3] is not None]))
