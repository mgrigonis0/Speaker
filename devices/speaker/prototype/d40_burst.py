"""d40: what a voiceless stop's closure and release sound like. Per t / k / p between voiced sounds (vowel / sonorant before,
vowel after): the closure's level (its middle 50 %), the release burst's peak (max |x| over 10 ms from the release) and
its 1 ms onset step (rms of the 1 ms after the release over the 1 ms before), all re the following vowel's middle rms.
    python3 d40_burst.py nus                 NUS-48E sung (release = the stop label's end)
    python3 d40_burst.py ours <prefix> ...   our renders (prefix.npy / .json / .art.pkl; release = the stop event's end)"""
import os, sys, glob, json, pickle, numpy as np
VOW = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split()); SON = VOW | set('m n ng l r w y'.split())


def db(s): return 10 * np.log10(np.mean(np.asarray(s) ** 2) + 1e-20) if len(s) else np.nan


def one(x, sr, c0, c1, v0, v1):
    i = lambda t: int(t * sr)
    v = x[i(v0 + 0.3 * (v1 - v0)):i(v0 + 0.7 * (v1 - v0))]
    if len(v) < 100 or c1 - c0 < 0.02: return None
    ref = db(v); cl = x[i(c0 + 0.25 * (c1 - c0)):i(c0 + 0.75 * (c1 - c0))]
    burst = x[i(c1):i(c1 + 0.010)]; m = int(0.001 * sr)
    # the release's sharpest 1 ms step within +-5 ms of the label (labels are +-5 ms)
    steps = [db(x[k:k + m]) - db(x[k - m:k]) for k in range(i(c1 - 0.005), i(c1 + 0.005), max(m // 4, 1))]
    return dict(closure=db(cl) - ref, burst_pk=20 * np.log10(np.abs(burst).max() + 1e-12) - 0.5 * ref - 0.5 * ref + 0.0 if False else 20 * np.log10((np.abs(burst).max() + 1e-12) / (np.sqrt(np.mean(v ** 2)) + 1e-12)),
                step=float(np.nanmax(steps)) if steps else np.nan)


def nus():
    from scipy.io import wavfile
    R = []
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x; x = x / (np.abs(x).max() + 1e-9)
        for k in range(1, len(P) - 1):
            if P[k][2] in ('t', 'k', 'p') and P[k - 1][2] in SON and P[k + 1][2] in VOW:
                r = one(x, sr, P[k][0], P[k][1], P[k + 1][0], P[k + 1][1])
                if r: r['ph'] = P[k][2]; R.append(r)
    return R


def ours(prefixes):
    R = []
    for p in prefixes:
        x = np.load(p + '.npy'); sr = json.load(open(p + '.json'))['fs']; x = x / (np.abs(x).max() + 1e-9)
        ev = sorted(pickle.load(open(p + '.art.pkl', 'rb'))['events'], key=lambda e: e[2]); vt = pickle.load(open(p + '.art.pkl', 'rb'))['vowel_targets']
        for k, e in enumerate(ev):
            if e[1] not in ('t', 'k', 'p') or e[0] != 'stop': continue
            nxt = [f[2] for f in ev[k + 1:]] + [e[3] + 0.4]
            if any(e[3] - 0.01 <= tv <= e[3] + 0.06 for tv, _ in vt) or True:
                v1 = min(nxt) if min(nxt) > e[3] + 0.08 else None
                if v1 is None: continue
                r = one(x, sr, e[2], e[3], e[3] + 0.02, v1)
                if r: r['ph'] = e[1]; R.append(r)
    return R


if __name__ == '__main__' and sys.argv[1] != 'tail':
    R = nus() if sys.argv[1] == 'nus' else ours(sys.argv[2:])
    for ph in ('t', 'k', 'p', None):
        S = [r for r in R if ph is None or r['ph'] == ph]
        if S: print('%-4s n %4d  closure %6.1f dB  burst peak %6.1f dB  1-ms step %5.1f dB  (re the vowel rms; medians)' % (
            ph or 'all', len(S), np.nanmedian([r['closure'] for r in S]), np.nanmedian([r['burst_pk'] for r in S]), np.nanmedian([r['step'] for r in S])))


def voice_tail(x, sr, c0, c1):
    """ms of voicing into a closure that starts at c0 (Praat cc, 5 ms): the last voiced frame of the run that crosses c0"""
    import parselmouth
    i0 = max(int((c0 - 0.1) * sr), 0); i1 = int(c1 * sr)
    p = parselmouth.Sound(x[i0:i1], sr).to_pitch_cc(time_step=0.005, pitch_floor=70, pitch_ceiling=1100)
    ts = p.xs() + i0 / sr; f = p.selected_array['frequency']
    k = np.searchsorted(ts, c0)
    if k >= len(f) or k == 0 or f[k - 1] <= 0: return 0.0
    j = k
    while j < len(f) and f[j] > 0 and ts[j] < c1: j += 1
    return 1000 * (ts[j - 1] - c0) if j > k else 0.0


if __name__ == '__main__' and sys.argv[1] == 'tail':
    from scipy.io import wavfile
    T = {}
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x; x = x / (np.abs(x).max() + 1e-9)
        for k in range(1, len(P) - 1):
            if P[k][2] in ('t', 'k', 'p') and P[k - 1][2] in SON and P[k + 1][2] in VOW and P[k][1] - P[k][0] >= 0.04:
                T.setdefault(P[k][2], []).append((voice_tail(x, sr, P[k][0], P[k][1]), P[k][1] - P[k][0]))
    for ph, v in T.items():
        a = np.array(v); print('%s n %d  voicing into the closure: median %.0f ms (IQR %.0f-%.0f), %.0f %% of the closure; fully voiced %.0f %%' % (
            ph, len(a), np.median(a[:, 0]), *np.percentile(a[:, 0], [25, 75]), 100 * np.median(a[:, 0] / 1000 / a[:, 1]), 100 * np.mean(a[:, 0] / 1000 >= a[:, 1] - 0.01)))
