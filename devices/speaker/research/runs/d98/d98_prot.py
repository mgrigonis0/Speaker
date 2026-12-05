"""d98: the plan's lip protrusion (x[:, 8]) and lip height (x[:, 7]) per frame around the ng release (captured from
score.body_geometry), with the vowel targets' protrusion for her / his ng, ih, ah, s."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); os.chdir(PROTO)
import cfg, line_probe as LP, score as S
cap = {}; _bg = S.body_geometry
def bg(M):
    cap['x'] = M['x'].copy(); cap['tt'] = M['tt'].copy(); return _bg(M)
S.body_geometry = bg
notes = [(m - 7, d) for m, d in [(62, .4), (64, .5), (62, .4), (60, .5), (62, .4)]]
y, fs, art = LP.render_ours('she would sing a song', notes)
t0 = [e[3] for e in art['events'] if e[1] == 'ng'][0]; x = cap['x']; tt = cap['tt']
T = S.targets(); print('targets prot / lip_h:', {k: (round(float(T[k][8]), 2), round(float(T[k][7]), 2)) for k in ('ng', 'ih', 'ah', 's', 'aw', 'uh') if k in T})
for t in np.arange(t0 - 0.06, t0 + 0.1, 0.01):
    i = int(np.argmin(np.abs(tt - t))); print('%+4.0f ms  prot %.3f  lip_h %.3f' % ((t - t0) * 1000, x[i, 8], x[i, 7]))
