"""Stop edges (2026-11-10, after listening session 1; stage 1 stops batch).

    python3 stop_edges.py <render tag> [fast|full|women|calib]     -> research/runs/<tag>/edges.json and a table

For every b d g p t k in the bench lines, ours and the man at the same timing: 3-8 kHz level at the closing edge (first
15 ms of the stop), in the hold, at the release (last 15 ms + 15 ms after), and the 0.1-5 kHz level in the hold, all dB re
the file's vowels, floored at -60. Matches what the ear named in session 1: hiss where it should not be (closing),
cuts (dead holds), missing p / t (weak releases). Per stop and number: median of ours - man; |error| summed per stop.
Split by fit songs (05, 11) and test songs (15, 20).
"""
import os, sys, json, glob
import numpy as np
import human_bench as HB
from scipy.signal import butter, sosfiltfilt

STOPS = ('b', 'd', 'g', 'p', 't', 'k')
COLS = ('closing', 'hold', 'release', 'hold_level')
FIT_SONGS = ('05', '11')


def measure(path, seg):
    sr, x = HB.read_wav(path)
    e = lambda lo, hi: sosfiltfilt(butter(4, [lo, hi], 'band', fs=sr, output='sos'), x) ** 2
    hf, lf = e(3000, 8000), e(100, 5000)
    vv = np.median([np.mean(lf[int(a * sr):int(b * sr)]) for a, b, p in seg if p in HB.VOWELS])
    db = lambda s, a, b: max(-60.0, 10 * np.log10(np.mean(s[max(0, int(a * sr)):int(b * sr)]) / vv + 1e-12))
    out = []
    for a, b, p in seg:
        if p in STOPS and b - a >= 0.04:
            out.append((p, db(hf, a, a + 0.015), db(hf, a + 0.015, b - 0.015), db(hf, b - 0.015, b + 0.015), db(lf, a + 0.015, b - 0.015)))
    return out


def run(tag, which='fast'):
    import bench
    ph = dict(fast=bench.FAST, full=bench.FULL, women=bench.FULL_W).get(which)   # women: step 4, both bodies (2026-11-12)
    files = sorted(glob.glob(os.path.join(HB.REN, 'hb_*_%s.json' % tag)))
    if ph is not None:
        want = {'hb_%s_p%02d_%s.json' % (f, i, tag) for f, i in ph}
        files = [f for f in files if os.path.basename(f) in want]
    rows = []
    for j in files:
        J = json.load(open(j)); fn = os.path.basename(j)[:-5]; HB.ensure_files(fn, J)
        seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        O = measure(os.path.join(HB.REN, fn + '.wav'), seg)
        M = measure(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (J['name'], J['idx'])), seg)
        song = J['name'].split('_')[-1]
        for o, m in zip(O, M):
            rows.append(dict(p=o[0], fit=song in FIT_SONGS, ours=list(o[1:]), man=list(m[1:])))
    return rows


def table(rows, title=''):
    res = {}
    print(title + '  (median dB re vowels; ours / man / ours-man)')
    print('%-3s %4s  %-20s %-20s %-20s %-20s  |err|' % ('', 'n', *COLS))
    for grp in ('fit', 'test', 'all'):
        R = [r for r in rows if grp == 'all' or r['fit'] == (grp == 'fit')]
        tot = []
        for p in STOPS:
            Q = [r for r in R if r['p'] == p]
            if not Q: continue
            O = np.array([r['ours'] for r in Q]); M = np.array([r['man'] for r in Q])
            d = np.median(O - M, 0); err = float(np.sum(np.abs(d)))
            res.setdefault(grp, {})[p] = dict(n=len(Q), ours=np.median(O, 0).tolist(), man=np.median(M, 0).tolist(), diff=d.tolist(), err=err)
            tot.append((len(Q), err))
            if grp != 'all':
                print('%-3s %4d  %s  %5.1f   [%s]' % (p, len(Q), '  '.join('%5.0f %5.0f %+5.0f' % (np.median(O[:, i]), np.median(M[:, i]), d[i]) for i in range(4)), err, grp))
        if tot:
            res[grp]['_mean_err'] = float(sum(n * e for n, e in tot) / sum(n for n, e in tot))
            print('    %s: mean |err| per stop (weighted) %.1f dB' % (grp, res[grp]['_mean_err']))
    return res


if __name__ == '__main__':
    tag = sys.argv[1]; which = sys.argv[2] if len(sys.argv) > 2 else 'full'
    rows = run(tag, which)
    res = table(rows, '%s (%s, %d stops)' % (tag, which, len(rows)))
    d = os.path.join(HB.HERE, '..', 'research', 'runs', tag); os.makedirs(d, exist_ok=True)
    json.dump(dict(which=which, result=res), open(os.path.join(d, 'edges.json'), 'w'), indent=1)
