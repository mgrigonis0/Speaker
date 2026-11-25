"""d43: how abruptly fricatives start and stop, singers vs ours. For every s / sh / f / th / z / h token: the level
envelope (4 ms windows, 1 ms steps) within 30 ms of its start and of its end; the largest rise over 2 ms near the start
and the largest fall over 2 ms near the end (dB), and the dip between it and the next sound re the fricative's own
middle level. A sudden step in the hiss (a source switched between frames) reads as a click.
    python3 d43_edges.py nus [M|F]
    python3 d43_edges.py ours TAG        renders/asr/TAG/*.wav, events from today's plan"""
import os, sys, glob, json, numpy as np
FR = {'s': 's', 'sh': 'sh', 'f': 'f', 'th': 'th', 'z': 'z', 'hh': 'h', 'h': 'h'}


def env(x, sr, t0, t1):
    ts = np.arange(max(t0, 0.0), t1, 0.001)
    return np.array([10 * np.log10(np.mean(x[int(t * sr):int((t + 0.004) * sr)] ** 2) + 1e-12) for t in ts])


def one(x, sr, a, b):
    if b - a < 0.04: return None
    mid = 10 * np.log10(np.mean(x[int((a + 0.3 * (b - a)) * sr):int((b - 0.3 * (b - a)) * sr)] ** 2) + 1e-12)
    e0 = env(x, sr, a - 0.03, a + 0.03); e1 = env(x, sr, b - 0.03, b + 0.03)
    if len(e0) < 10 or len(e1) < 10: return None
    return {'rise': float(np.max(e0[2:] - e0[:-2])), 'fall': float(np.max(e1[:-2] - e1[2:])), 'dip': float(np.min(e1) - mid)}


def nus(sex='M'):
    import atlas as AT
    from scipy.io import wavfile
    R = {}
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        if (os.path.basename(lab).split('_')[0] in AT.MEN) != (sex == 'M'): continue
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x
        for l in open(lab):
            if not l.strip(): continue
            a, b, p = l.split()
            if p in FR:
                r = one(x, sr, float(a), float(b))
                if r: R.setdefault(FR[p], []).append(r)
    return R


def ours(tag):
    os.environ.setdefault('SUITE_SET', '3')
    import lyrics as LY, score as SC, asr_suite as S
    from scipy.io import wavfile
    R = {}
    for fn in sorted(glob.glob('../renders/asr/%s/*.wav' % tag)):
        k = os.path.basename(fn)[:-4]
        if k not in S.SUITE: continue
        sr, x = wavfile.read(fn); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
        T_, N_ = S.SUITE[k]; notes, vt, ev, Tend = SC.timeline(LY.parse(T_, N_))
        for e in ev:
            p = e[1].lower()
            if p in FR:
                r = one(x, sr, e[2], e[3])
                if r: r['where'] = '%s %.2f' % (k, e[2]); R.setdefault(FR[p], []).append(r)
    return R


if __name__ == '__main__':
    R = nus(sys.argv[2] if len(sys.argv) > 2 else 'M') if sys.argv[1] == 'nus' else ours(sys.argv[2])
    name = 'nus' if sys.argv[1] == 'nus' else sys.argv[2]
    out = {}
    for c in ['s', 'sh', 'f', 'th', 'z', 'h']:
        if c not in R: continue
        rs = R[c]; out[c] = {'n': len(rs)}
        for k in ('rise', 'fall', 'dip'):
            v = [r[k] for r in rs]; out[c][k] = [float(np.median(v)), float(np.percentile(v, 90))]
        print('%-4s %-3s n %4d  rise %5.1f (90%% %5.1f)  fall %5.1f (90%% %5.1f)  dip %6.1f' % (name[:4], c, len(rs), *out[c]['rise'], *out[c]['fall'], out[c]['dip'][0]))
        if sys.argv[1] != 'nus':
            worst = sorted(rs, key=lambda r: -max(r['rise'], r['fall']))[:3]
            print('      worst: ' + '; '.join('%s rise %.1f fall %.1f' % (r['where'], r['rise'], r['fall']) for r in worst))
    os.makedirs('../research/runs/d43', exist_ok=True)
    json.dump(out, open('../research/runs/d43/edges_%s.json' % name, 'w'), indent=1)
