"""D9 (2026-11-18): what pitch and the formants do in the first 250 ms of a vowel after a consonant. Men (the bench's own
phrases) vs ours vs CHIMERA. Measurement only.

Per consonant -> vowel boundary (the consonant's label end b): F0 (Praat, semitones) and F1-F3 (Praat Burg, Hz) every
5 ms from b to b + 0.25 s (or the vowel's end), each re its value at the end of that window (the vowel's settled value).
  - dev: the largest |deviation| in the first 150 ms
  - rev: direction reversals of the 5 ms steps larger than a floor (F0 0.15 st, F 25 Hz): back-and-forth = wobble
  - rough: the median |5 ms step| (Hz or st): quick flutter
Mean trajectories per class are drawn to runs/d9/after_<tag>.png.
    python3 after_probe.py TAG
"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, bench as BE
CLS = {'nasal': ('m', 'n', 'ng'), 'stop': ('p', 'b', 't', 'd', 'k', 'g'), 'fric': ('s', 'z', 'sh', 'f', 'v', 'th', 'dh', 'hh'),
       'liquid': ('l', 'r', 'w', 'y')}
T = np.arange(0.0, 0.25, 0.005)
FLOOR = dict(f0=0.15, f1=25.0, f2=25.0, f3=25.0)


def tracks(path, seg):
    s = parselmouth.Sound(path)
    P = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=600)
    F = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    out = []
    for i in range(len(seg) - 1):
        (a, b, p), (c, d, q) = seg[i], seg[i + 1]
        if q not in HB.VOWELS or p in HB.VOWELS: continue
        k = [n for n, v in CLS.items() if p in v]
        if not k: continue
        ts = b + T; ts = ts[ts < d]
        if len(ts) < 16: continue
        r = dict(cls=k[0], ph=p)
        f0 = np.array([P.get_value_at_time(u) for u in ts])
        r['f0'] = 12 * np.log2(f0 / np.nanmedian(f0[-6:])) if np.isfinite(f0[-6:]).sum() >= 3 else None
        for j in (1, 2, 3):
            f = np.array([F.get_value_at_time(j, u) for u in ts]); r['f%d' % j] = f - np.nanmedian(f[-6:])
        out.append(r)
    return out


def stats(x, fl):
    x = x[np.isfinite(x)] if x is not None else np.array([])
    if len(x) < 12: return None
    st = np.diff(x); big = st[np.abs(st) > fl]
    return dict(dev=float(np.abs(x[:30]).max()), rev=int((np.diff(np.sign(big)) != 0).sum()), rough=float(np.median(np.abs(st))))


def collect(kind, tag):
    R = []
    for name, idx in BE.FAST:
        if kind == 'chimera':
            import cx_probe as CX
            fn = os.path.join(HB.REN, 'cx', 'cx_%s_p%02d' % (name, idx)); S = json.load(open(fn + '.seg.json'))['segments']
            R += tracks(fn + '.wav', [(a, b, CX.IPA2.get(i, i)) for a, b, i, k in S]); continue
        fn = os.path.join(HB.REN, 'hb_%s_p%02d_%s' % (name, idx, tag)); J = json.load(open(fn + '.json'))
        seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        R += tracks(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (name, idx)) if kind == 'man' else fn + '.wav', seg)
    return R


def table(R):
    res = {}
    for c in list(CLS) + ['all']:
        S = [r for r in R if c == 'all' or r['cls'] == c]
        row = {'n': len(S)}
        for key in ('f0', 'f1', 'f2', 'f3'):
            st = [s for s in (stats(r[key], FLOOR[key]) for r in S) if s]
            if st: row[key] = {m: round(float(np.median([s[m] for s in st])), 2) for m in ('dev', 'rev', 'rough')}
        res[c] = row
    return res


if __name__ == '__main__':
    tag = sys.argv[1]; allr = {}; out = {}
    for kind in ('man', 'ours', 'chimera'):
        R = collect(kind, tag); allr[kind] = R; out[kind] = table(R)
        for c, row in out[kind].items():
            print('%-8s %-7s n%3d ' % (kind, c, row['n']) + ' | '.join(
                '%s dev %5.1f rev %2.0f rough %5.2f' % (k, row[k]['dev'], row[k]['rev'], row[k]['rough']) for k in ('f0', 'f1', 'f2', 'f3') if k in row))
    d = os.path.join(HERE, '..', 'research', 'runs', 'd9'); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, 'after_%s.json' % tag), 'w'), indent=1)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 4, figsize=(16, 9), sharex=True)
    for j, c in enumerate(('nasal', 'stop', 'fric')):
        for i, key in enumerate(('f0', 'f1', 'f2', 'f3')):
            for kind, col in (('man', 'k'), ('ours', 'C3'), ('chimera', 'C0')):
                X = [r[key][:len(T)] for r in allr[kind] if r['cls'] == c and r[key] is not None]
                M = np.full((len(X), len(T)), np.nan)
                for q, x in enumerate(X): M[q, :len(x)] = x
                if len(X): ax[j, i].plot(T * 1000, np.nanmedian(M, 0), col, label=kind)
            ax[j, i].set_title('%s after %s (%s)' % (key.upper(), c, 'st' if key == 'f0' else 'Hz')); ax[j, i].axhline(0, color='0.8')
    ax[0, 0].legend(); [a.set_xlabel('ms after the consonant') for a in ax[-1]]
    plt.tight_layout(); plt.savefig(os.path.join(d, 'after_%s.png' % tag), dpi=70)
