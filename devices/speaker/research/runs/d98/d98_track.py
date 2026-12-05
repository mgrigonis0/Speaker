"""d98: F0, F1, F2, level every 5 ms from 40 ms before to 160 ms after the ng release in "would sing a song" (as d98_ng)."""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); os.chdir(PROTO)
import cfg, line_probe as LP
notes = [(m - 7, d) for m, d in [(62, .4), (64, .5), (62, .4), (60, .5), (62, .4)]]
y, fs, art = LP.render_ours('she would sing a song', notes); y = np.nan_to_num(np.asarray(y, float))
t0 = [e[3] for e in art['events'] if e[1] == 'ng'][0]
s = parselmouth.Sound(y / np.abs(y).max(), float(fs)); p = s.to_pitch_ac(time_step=0.005, pitch_floor=80, pitch_ceiling=700)
fm = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500 if os.environ.get('V2_BODY') == 'female' else 5000)
it = s.to_intensity(80, 0.005)
for t in np.arange(t0 - 0.04, t0 + 0.161, 0.01):
    print('%+4.0f ms  F0 %5.0f  F1 %5.0f  F2 %5.0f  F3 %5.0f  dB %5.1f' % ((t - t0) * 1000, p.get_value_at_time(t) or 0, fm.get_value_at_time(1, t), fm.get_value_at_time(2, t), fm.get_value_at_time(3, t), it.get_value(t) or 0))
