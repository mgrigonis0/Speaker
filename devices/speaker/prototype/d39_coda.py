"""d39: a word-final stop + fricative coda after a vowel, as sung (GTSinger / NUS via refs.py, mode 'sung') and ours.
For each token: the stop's and the fricative's durations, the fricative's hiss (3-8 kHz) and its whole level against the
vowel's middle (broadband), its voiced share (Praat cc), and the vowel -> stop -> fricative envelope (5 ms) for plots.
    python3 d39_coda.py refs [word ...]          (default: words cards beds heads hands friends kids birds)
    python3 d39_coda.py ours <render prefix> <stop-onset time s>   (prefix.npy / .json / .art.pkl)"""
import os, sys, json, pickle, numpy as np
from scipy.signal import butter, sosfiltfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())


def db(s): return 10 * np.log10(np.mean(s ** 2) + 1e-20) if len(s) > 4 else np.nan


def voiced_share(x, sr, a, b):
    """a, b in x's own clock; the tracker runs on a 0.1 s margin around them only"""
    import parselmouth
    i0 = max(int((a - 0.1) * sr), 0); i1 = min(int((b + 0.1) * sr), len(x))
    p = parselmouth.Sound(x[i0:i1], sr).to_pitch_cc(time_step=0.005, pitch_floor=70, pitch_ceiling=1000)
    ts = p.xs() + i0 / sr; f = p.selected_array['frequency']; m = (ts >= a) & (ts <= b)
    return float(np.mean(f[m] > 0)) if m.sum() >= 2 else np.nan


def measure(x, sr, va, vb, sa, sb, fa, fb, t0=0.0):
    """times absolute; x starts at t0"""
    i = lambda t: int((t - t0) * sr)
    j0 = max(min(i(va), i(sa), i(fa)) - int(0.05 * sr), 0); j1 = min(max(i(vb), i(fb)) + int(0.05 * sr), len(x))
    hf = np.zeros_like(x); hf[j0:j1] = sosfiltfilt(butter(4, [3000, min(8000, 0.45 * sr)], 'bandpass', fs=sr, output='sos'), x[j0:j1])
    vm = x[i(va + 0.3 * (vb - va)):i(va + 0.7 * (vb - va))]
    return dict(stop=sb - sa, fric=fb - fa, f_hiss=db(hf[i(fa):i(fb)]) - db(vm), f_lev=db(x[i(fa):i(fb)]) - db(vm),
                s_lev=db(x[i(sa):i(sb)]) - db(vm), f_vsh=voiced_share(x, sr, fa - t0, fb - t0))


def refs(words):
    import refs as RF
    I = json.load(open(RF.INDEX)); rows = []
    for w in words:
        for t in I.get(w, []):
            if t['mode'] != 'sung': continue
            ph = [(a, b, p.lower().rstrip('012')) for a, b, p in t['phones']]
            if len(ph) < 3 or ph[-1][2] not in ('z', 's') or ph[-2][2] not in ('d', 't') or ph[-3][2] not in V | {'r', 'n', 'l'}:
                continue
            vi = max(k for k in range(len(ph) - 2) if ph[k][2] in V)
            x, sr, t0 = RF.load(t, pad=0.1)
            r = measure(x, sr, ph[vi][0], ph[vi][1], ph[-2][0], ph[-2][1], ph[-1][0], ph[-1][1], t0)
            r['word'] = w; r['sex'] = t.get('sex'); rows.append(r)
    return rows


def ours(prefix, t_stop):
    x = np.load(prefix + '.npy'); sr = json.load(open(prefix + '.json'))['fs']; x = x / (np.abs(x).max() + 1e-9)
    ev = pickle.load(open(prefix + '.art.pkl', 'rb'))['events']
    k = min(range(len(ev)), key=lambda j: abs(ev[j][2] - t_stop)); s = ev[k]; f = ev[k + 1]
    prev = max([e[3] for e in ev if e[3] <= s[2] - 0.05] + [s[2] - 0.25])
    return measure(x, sr, prev, s[2], s[2], s[3], f[2], f[3])


KEYS = ['stop', 'fric', 's_lev', 'f_lev', 'f_hiss', 'f_vsh']
if __name__ == '__main__':
    if sys.argv[1] in ('nus', 'nusz', 'oursz'): pass
    elif sys.argv[1] == 'refs':
        R = refs(sys.argv[2:] or 'words cards beds heads hands friends kids birds needs roads'.split())
        print('sung stop+fricative codas, n %d (%s)' % (len(R), ', '.join(sorted(set(r['word'] for r in R)))))
        for k in KEYS:
            v = np.array([r[k] for r in R], float); v = v[np.isfinite(v)]
            print('  %-7s median %7.3f  IQR %7.3f .. %7.3f' % (k, np.median(v), *np.percentile(v, [25, 75])))
    else:
        r = ours(sys.argv[2], float(sys.argv[3])); print(' '.join('%s %.3f' % (k, r[k]) for k in KEYS))


def nus(pairs=(('d', 'z'), ('t', 's'))):
    """the same measure on NUS-48E sung labels: vowel / r / n / l, then the stop, then the fricative, then a pause or a
    consonant (word-final codas: 'words can', 'its fleece')"""
    import glob
    from scipy.io import wavfile
    D = '/home/claude/data'; rows = []
    for lab in sorted(glob.glob(D + '/nus/*_sing_*.txt')):
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        hits = [i for i in range(1, len(P) - 2) if (P[i][2], P[i + 1][2]) in pairs and P[i - 1][2] in V | {'r', 'n', 'l'}
                and P[i + 2][2] not in V]
        if not hits: continue
        sr, x = wavfile.read(D + '/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x; x /= np.abs(x).max() + 1e-9
        for i in hits:
            vi = max(k for k in range(i) if P[k][2] in V)
            r = measure(x, sr, P[vi][0], P[vi][1], P[i][0], P[i][1], P[i + 1][0], P[i + 1][1])
            r['word'] = P[i][2] + P[i + 1][2]; rows.append(r)
    return rows


if __name__ == '__main__' and sys.argv[1] == 'nus':
    for pr in ((('d', 'z'),), (('t', 's'),)):
        R = nus(pr)
        print('NUS sung %s+%s codas, n %d' % (pr[0][0], pr[0][1], len(R)))
        for k in KEYS:
            v = np.array([r[k] for r in R], float); v = v[np.isfinite(v)]
            if len(v): print('  %-7s median %7.3f  IQR %7.3f .. %7.3f' % (k, np.median(v), *np.percentile(v, [25, 75])))


def nus_z(fr='z'):
    """every NUS sung fricative `fr` after a vowel / sonorant / voiced stop and before a pause or a consonant"""
    import glob
    from scipy.io import wavfile
    D = '/home/claude/data'; rows = []
    for lab in sorted(glob.glob(D + '/nus/*_sing_*.txt')):
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        hits = [i for i in range(1, len(P) - 1) if P[i][2] == fr and P[i - 1][2] in V | {'r', 'n', 'l', 'm', 'd'}
                and P[i + 1][2] not in V and any(P[k][2] in V for k in range(i))]
        if not hits: continue
        sr, x = wavfile.read(D + '/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x; x /= np.abs(x).max() + 1e-9
        for i in hits:
            vi = max(k for k in range(i) if P[k][2] in V)
            r = measure(x, sr, P[vi][0], P[vi][1], P[i - 1][0], P[i - 1][1], P[i][0], P[i][1]); r['next'] = P[i + 1][2]; rows.append(r)
    return rows


if __name__ == '__main__' and sys.argv[1] == 'nusz':
    R = nus_z(sys.argv[2] if len(sys.argv) > 2 else 'z')
    for sel, nm in ((R, 'all'), ([r for r in R if r['next'] not in ('sil', 'sp')], 'before a consonant')):
        print('NUS sung word-final fricative, %s, n %d' % (nm, len(sel)))
        for k in ['fric', 'f_lev', 'f_hiss', 'f_vsh']:
            v = np.array([r[k] for r in sel], float); v = v[np.isfinite(v)]
            if len(v): print('  %-7s median %7.3f  IQR %7.3f .. %7.3f' % (k, np.median(v), *np.percentile(v, [25, 75])))


def ours_all(prefixes, phones=('Z',), final_only=True):
    """every event of `phones` in our renders (word-final: followed by a pause or a consonant event within 30 ms, or the
    line's end); the vowel = from the last event that ends >= 50 ms before it (else 0.25 s before)"""
    rows = []
    for prefix in prefixes:
        x = np.load(prefix + '.npy'); sr = json.load(open(prefix + '.json'))['fs']; x = x / (np.abs(x).max() + 1e-9)
        art = pickle.load(open(prefix + '.art.pkl', 'rb')); ev = sorted(art['events'], key=lambda e: e[2])
        for k, e in enumerate(ev):
            if e[1] not in phones: continue
            nxt = ev[k + 1] if k + 1 < len(ev) else None
            if final_only and nxt is not None and nxt[2] - e[3] > 0.03 and not any(abs(v[0] - e[3]) < 0.03 for v in []):
                # a vowel follows (an onset fricative): skip unless a consonant starts right after
                continue
            prev = [f for f in ev[:k] if f[3] <= e[2] - 0.05]
            va = prev[-1][3] if prev else e[2] - 0.25
            vb = [f for f in ev[:k] if f[2] > va]
            vb = vb[0][2] if vb else e[2]
            if vb - va < 0.06: continue
            r = measure(x, sr, va, vb, e[2], e[2], e[2], e[3]); r['where'] = prefix.split('/')[-1] + ' %.2f' % e[2]; rows.append(r)
    return rows


if __name__ == '__main__' and sys.argv[1] == 'oursz':
    ph = tuple(sys.argv[2].split(',')); R = ours_all(sys.argv[3:], ph)
    for r in R: print('  %-22s ' % r['where'] + ' '.join('%s %6.2f' % (k, r[k]) for k in ['fric', 'f_lev', 'f_hiss', 'f_vsh']))
    print('median n %d ' % len(R) + ' '.join('%s %6.2f' % (k, np.nanmedian([r[k] for r in R])) for k in ['fric', 'f_lev', 'f_hiss', 'f_vsh']))
