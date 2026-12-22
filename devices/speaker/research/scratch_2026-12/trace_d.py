import sys, os; sys.path.insert(0, '.'); import cfg, line_probe as LP, v2, numpy as np
v2.TRACE = 1
sh = float(sys.argv[1])
y, fs, art = LP.render_ours('a dough a dream a down a day', [(m + sh, d) for m, d in [(62, .35), (64, .45), (62, .35), (65, .45), (62, .35), (64, .45), (62, .35), (60, .8)]])
tr = v2.LAST_TRACE; FS = v2.FS; print('trace', None if tr is None else tr.shape, 'FS', FS)
P0 = art['_P0'] if '_P0' in art else None
for e in art['events']:
    if e[1] == 'd':
        i0 = int((e[3] - 0.03) * FS); i1 = int((e[3] + 0.04) * FS)
        seg = tr[i0:i1]; k = np.argmax(seg[:, 4]); j = np.argmax(seg[:, 2] * (seg[:, 0] < 0.3))
        print('d @%.3f: max dP %.0f dyn/cm2 (%.1f cmH2O) at %+.1f ms; peak jet speed %.0f cm/s at %+.1f ms (amin %.3f); lung %.1f cmH2O' % (
            e[3], seg[k, 4], seg[k, 4] / 980, (i0 + k) / FS * 1000 - e[3] * 1000, seg[j, 2], (i0 + j) / FS * 1000 - e[3] * 1000, seg[j, 0], seg[:, 1].max() ** 2 * 0.00114 / 2 / 980))
