"""S1b: fair /a/ comparison with VocalSet: the full singer (aspiration noise, motor-unit ripple, reflexes) sings
held /a/ notes at 7 pitches (MIDI 45-51, 110-156 Hz, 1.2 s each, 5.7 cmH2O); LTAS of each note's middle 0.7 s,
power-averaged over the notes, in 300 Hz bands re 80-1000 Hz, vs VocalSet low-note /a/ (s2z_f2_pitch_avg.vocalset).
Arg: 'old' = previous piriform sizes (1.98 x 0.8, 1.59 x 0.6).
Usage (from prototype/): python3 s1b_sung_ltas.py [old]"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import phys_tract as P
if 'old' in sys.argv:
    P.PIRIFORM = ((1.98, 0.8), (1.59, 0.6))
import singer as S
import s2z_f2_pitch_avg as M
M.E = np.arange(400, 5500, 300)
tag = 'old' if 'old' in sys.argv else 'new'
if tag == 'old':
    S.ENGINE_TAG = S.ENGINE_TAG.replace('_pir175', '')
rows = []
for m in range(45, 52):
    y, log = S.sing([(m, 1.2, 'aa')], P0=5.7)
    seg = y[int(0.35 * 44100):int(1.05 * 44100)]
    f, Pw = M.spec(seg, 44100); rows.append(M.bands_from(f, Pw))
    print(tag, 'midi', m, flush=True)
R = np.array(rows); em = 10 * np.log10(np.mean(10 ** (R / 10), 0))
Vs = M.vocalset(); md = np.median(Vs, 0); lo, hi = np.percentile(Vs, [25, 75], 0)
for a, b, e, mm, l, h in zip(M.E[:-1], M.E[1:], em, md, lo, hi):
    print(f'{a:4d}-{b:4d}  singers {mm:6.1f} [{l:6.1f},{h:6.1f}]  engine {e:6.1f}  diff {e - mm:+5.1f}')
json.dump(dict(edges=M.E.tolist(), engine=em.tolist(), singers=md.tolist(), iqr=[lo.tolist(), hi.tolist()]),
          open(f'../renders/s1b_sung_ltas_{tag}.json', 'w'), indent=1)
