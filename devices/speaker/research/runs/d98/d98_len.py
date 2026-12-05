"""d98: the tract's length per frame around the ng release (art['lens']), and the lip area (last cell)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); os.chdir(PROTO)
import cfg, line_probe as LP
notes = [(m - 7, d) for m, d in [(62, .4), (64, .5), (62, .4), (60, .5), (62, .4)]]
y, fs, art = LP.render_ours('she would sing a song', notes)
t0 = [e[3] for e in art['events'] if e[1] == 'ng'][0]; L = np.atleast_1d(art['lens']); A = np.asarray(art['areas']); dur = len(y) / fs
n = A.shape[0]; print('frames', n, 'lens', L.shape)
for t in np.arange(t0 - 0.06, t0 + 0.16, 0.01):
    i = min(int(t / dur * n), n - 1); print('%+4.0f ms  length %.2f cm  lip area %.2f  min area %.3f' % ((t - t0) * 1000, L[min(i, len(L) - 1)] if L.ndim else L, A[i][-1], A[i].min()))
