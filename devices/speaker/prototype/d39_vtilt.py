"""d39: how bright are sung vowels? Level above 1.5 kHz (1.5-8 kHz) re broadband, the vowel's middle 40 %, per vowel:
NUS-48E men (sung) vs our renders (prefix.npy / .json / .art.pkl; the vowel = its target time to the next event).
    python3 d39_vtilt.py men | ours <prefix> ...  -> per-vowel medians (SEX=F: the NUS women)
    python3 d39_vtilt.py bands <prefix> ...       -> octave-band spectra of ah / iy / eh / aa, ours vs the NUS men"""
import os, sys, glob, json, pickle, numpy as np
from scipy.signal import butter, sosfiltfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
def db(s): return 10 * np.log10(np.mean(s ** 2) + 1e-20)
def tilt(x, sr, a, b):
    s = x[int((a + 0.3 * (b - a)) * sr):int((a + 0.7 * (b - a)) * sr)]
    if len(s) < int(0.03 * sr): return None
    h = sosfiltfilt(butter(4, [1500, 8000], 'bandpass', fs=sr, output='sos'), s)
    return db(h) - db(s)
def men():
    import atlas as AT
    from scipy.io import wavfile
    R = {}
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        if (os.path.basename(lab).split('_')[0] in AT.MEN) != (os.environ.get('SEX', 'M') == 'M'): continue
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x
        for l in open(lab):
            a, b, p = l.split(); a, b = float(a), float(b)
            if p in V and b - a > 0.15:
                t = tilt(x, sr, a, b)
                if t is not None: R.setdefault(p, []).append(t)
    return R
INV = {'a': 'aa', 'ae': 'ae', 'ah': 'ah', 'o': 'ao', 'e': 'eh', 'er': 'er', 'i': 'iy', 'ih': 'ih', 'u': 'uw', 'uh': 'uh'}
def ours(prefixes):
    R = {}
    for p in prefixes:
        x = np.load(p + '.npy'); sr = json.load(open(p + '.json'))['fs']; art = pickle.load(open(p + '.art.pkl', 'rb'))
        ev = sorted(art['events'], key=lambda e: e[2]); vt = art['vowel_targets']
        for k, (t, v) in enumerate(vt):
            nxt = min([e[2] for e in ev if e[2] > t + 0.02] + [vt[k + 1][0] if k + 1 < len(vt) else t + 0.4])
            if nxt - t > 0.15:
                tl = tilt(x, sr, t, nxt)
                if tl is not None: R.setdefault(v, []).append(tl)
    return R
if __name__ == '__main__' and sys.argv[1] not in ('bands', 'formants'):
    R = men() if sys.argv[1] == 'men' else ours(sys.argv[2:])
    allv = [q for v in R.values() for q in v]
    print('all n %d median %.1f' % (len(allv), np.median(allv)))
    for v in sorted(R, key=lambda v: -len(R[v]))[:12]: print('  %-4s n %4d  %.1f' % (v, len(R[v]), np.median(R[v])))


BANDS = [(176, 354), (354, 707), (707, 1414), (1414, 2828), (2828, 5657), (5657, 11314)]
def bands(x, sr, a, b):
    from scipy.signal import welch
    s = x[int((a + 0.3 * (b - a)) * sr):int((a + 0.7 * (b - a)) * sr)]
    if len(s) < int(0.03 * sr): return None
    f, P = welch(s, sr, nperseg=min(len(s), 2048))
    L = np.array([10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-20) for lo, hi in BANDS])
    return L - L.max()
def collect(which, prefixes=None):
    R = {}
    if which in ('M', 'F'):
        import atlas as AT
        from scipy.io import wavfile
        for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
            if (os.path.basename(lab).split('_')[0] in AT.MEN) != (which == 'M'): continue
            sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
            x = x.mean(1) if x.ndim > 1 else x
            for l in open(lab):
                a, b, p = l.split(); a, b = float(a), float(b)
                if p in ('ah', 'iy', 'eh', 'aa') and b - a > 0.15:
                    q = bands(x, sr, a, b)
                    if q is not None: R.setdefault({'ah': 'ah', 'iy': 'ii', 'eh': 'eh', 'aa': 'aa'}[p], []).append(q)
    else:
        for p in prefixes:
            x = np.load(p + '.npy'); sr = json.load(open(p + '.json'))['fs']; art = pickle.load(open(p + '.art.pkl', 'rb'))
            ev = sorted(art['events'], key=lambda e: e[2]); vt = art['vowel_targets']
            for k, (t, v) in enumerate(vt):
                if v not in ('ah', 'ii', 'eh', 'aa'): continue
                nxt = min([e[2] for e in ev if e[2] > t + 0.02] + [vt[k + 1][0] if k + 1 < len(vt) else t + 0.4])
                if nxt - t > 0.15:
                    q = bands(x, sr, t, nxt)
                    if q is not None: R.setdefault(v, []).append(q)
    return {v: (len(q), np.median(q, 0)) for v, q in R.items()}
if __name__ == '__main__' and sys.argv[1] == 'bands':
    A = collect('M'); B = collect('O', sys.argv[2:])
    print('octave bands (Hz):', ' '.join('%d' % np.sqrt(lo * hi) for lo, hi in BANDS), '(dB re the loudest band)')
    for v in A:
        if v in B:
            print('%-3s men n %4d: %s' % (v, A[v][0], ' '.join('%6.1f' % q for q in A[v][1])))
            print('    ours n %3d: %s' % (B[v][0], ' '.join('%6.1f' % q for q in B[v][1])))
            print('    ours-men  : %s' % ' '.join('%+6.1f' % q for q in B[v][1] - A[v][1]))


def formants(which, prefixes=None, vow='ah'):
    import parselmouth
    F = []
    def one(x, sr, a, b):
        s = x[int((a + 0.3 * (b - a)) * sr):int((a + 0.7 * (b - a)) * sr)]
        fm = parselmouth.Sound(s, sr).to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5000)
        m = [[fm.get_value_at_time(i, t) for i in (1, 2, 3)] for t in fm.ts()]
        m = np.array(m, float)
        if len(m): F.append(np.nanmedian(m, 0))
    if which == 'M':
        import atlas as AT
        from scipy.io import wavfile
        for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
            if os.path.basename(lab).split('_')[0] not in AT.MEN: continue
            sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
            x = x.mean(1) if x.ndim > 1 else x
            for l in open(lab):
                a, b, p = l.split(); a, b = float(a), float(b)
                if p == vow and b - a > 0.15: one(x, sr, a, b)
    else:
        ov = {'iy': 'ii', 'ah': 'ah', 'eh': 'eh', 'aa': 'aa'}[vow]
        for p in prefixes:
            x = np.load(p + '.npy'); sr = json.load(open(p + '.json'))['fs']; art = pickle.load(open(p + '.art.pkl', 'rb'))
            ev = sorted(art['events'], key=lambda e: e[2]); vt = art['vowel_targets']
            for k, (t, v) in enumerate(vt):
                if v != ov: continue
                nxt = min([e[2] for e in ev if e[2] > t + 0.02] + [vt[k + 1][0] if k + 1 < len(vt) else t + 0.4])
                if nxt - t > 0.15: one(x, sr, t, nxt)
    F = np.array(F); return len(F), np.nanmedian(F, 0)
if __name__ == '__main__' and sys.argv[1] == 'formants':
    for vw in ('ah', 'eh', 'iy', 'aa'):
        a = formants('M', vow=vw); b = formants('O', sys.argv[2:], vow=vw)
        print('%-3s F1-F3 men (n %d) %s | ours (n %d) %s' % (vw, a[0], np.round(a[1]).astype(int), b[0], np.round(b[1]).astype(int)))
