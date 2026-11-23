"""d39: the click meter. A click = one excitation far stronger than the glottal pulses around it: the LPC residual (order 32,
25 ms frames) peak in each 3 ms window over the 75th percentile of the peaks within +-60 ms; > 4 = a flag (frames under
3 % of the line RMS skipped); flags within 15 ms = one event.
    python3 d39_click.py TAG ...      (renders/asr/TAG/*.wav: events per set and per line)
    python3 d39_click.py --wav a.wav  (flag times of one file)"""
import os, sys, json, numpy as np
from scipy.signal import lfilter, resample_poly
from scipy.linalg import solve_toeplitz
def resid(x, fs, order=32, win=0.025, hop=0.010):
    w = int(win*fs); h = int(hop*fs); e = np.zeros_like(x); han = np.hanning(w)
    for i in range(0, len(x)-w, h):
        s = x[i:i+w]*han; r = np.correlate(s, s, 'full')[w-1:w+order]
        if r[0] < 1e-10: continue
        r[0] *= 1.0001
        a = solve_toeplitz(r[:order], -r[1:order+1]); A = np.r_[1, a]
        seg = x[max(0,i-order):i+h]; y = lfilter(A, 1, seg)[-(h):] if i>=order else lfilter(A,1,seg)[-h:]
        e[i:i+h] = y
    return e


def events(x, sr, thr=4.0):
    x = x / (np.abs(x).max() + 1e-12)
    e = np.abs(resid(x, sr)); w = int(.003 * sr)
    pk = np.array([e[i:i + w].max() for i in range(0, len(e) - w, w)])
    lev = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(e) - w, w)]); gl = np.sqrt(np.mean(x ** 2))
    out = []; last = -10
    for k in range(len(pk)):
        nb = np.r_[pk[max(0, k - 20):max(0, k - 1)], pk[k + 2:k + 22]]
        if len(nb) < 10 or lev[k] < gl * 0.03: continue
        r = pk[k] / np.percentile(nb, 75)
        if r > thr:
            if k - last > 5: out.append((k * w / sr, r))
            elif r > out[-1][1]: out[-1] = (out[-1][0], r)
            last = k
    return out


if __name__ == '__main__':
    import glob
    from scipy.io import wavfile
    def rd(f):
        sr, x = wavfile.read(f); x = x.astype(float); return (x.mean(1) if x.ndim > 1 else x), sr
    if sys.argv[1] == '--wav':
        x, sr = rd(sys.argv[2]); print(' '.join('%.3f(x%.1f)' % ev for ev in events(x, sr)))
    else:
        for tag in sys.argv[1:]:
            per = {}
            for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders', 'asr', tag, '*.wav'))):
                x, sr = rd(f); per[os.path.basename(f)[:-4]] = len(events(x, sr))
            print(tag, 'events', sum(per.values()), ' '.join('%s:%d' % kv for kv in per.items() if kv[1]))
