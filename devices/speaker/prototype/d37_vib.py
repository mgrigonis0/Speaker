"""d37: real singers' vibrato as it unfolds in a held note (library sung vowels >= 0.7 s, NUS + GTSinger).
Per token (5 ms ac pitch, cents): the note's own pitch = 250 ms running median; the residual band-passed 3.5-8.5 Hz;
its Hilbert envelope = extent (half peak-to-peak, cents) over time; instantaneous rate from the phase.
  share   tokens whose plateau extent (median of the last half) > 20 c (a vibrato note)
  delay   time from the vowel's start until the extent reaches half its plateau (vibrato notes)
  extent  plateau extent, c        rate   median rate, Hz        rate_sd  sd of the rate inside the note, Hz
  ext_cv  extent's coefficient of variation in the plateau       by duration bins
    python3 d37_vib.py M|F          (ours: python3 d37_vib.py ours DIR M|F — voiced stretches >= 0.7 s)"""
import os, sys, json, glob
import numpy as np, parselmouth
from scipy.signal import butter, sosfiltfilt, hilbert
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
SOS = butter(2, [3.5, 8.5], 'band', fs=200, output='sos')


def analyse(f):
    """f: Hz per 5 ms (all voiced) -> dict or None"""
    if len(f) < 140: return None
    c = 1200 * np.log2(f / 440.0)
    med = np.array([np.median(c[max(0, i - 25):i + 26]) for i in range(len(c))])
    r = c - med
    v = sosfiltfilt(SOS, r)
    h = hilbert(v); env = np.abs(h); ph = np.unwrap(np.angle(h)); inst = np.diff(ph) / (2 * np.pi) * 200
    n = len(env); t = np.arange(n) * 0.005
    plat = float(np.median(env[n // 2:]))
    k = np.where(env >= 0.5 * plat)[0]
    delay = float(t[k[0]]) if len(k) else np.nan
    rr = inst[n // 2:]; rr = rr[(rr > 2) & (rr < 12)]
    return dict(dur=n * 0.005, ext=plat, delay=delay, rate=float(np.median(rr)) if len(rr) else np.nan,
                rate_sd=float(np.std(rr)) if len(rr) else np.nan, ext_cv=float(np.std(env[n // 2:]) / (np.mean(env[n // 2:]) + 1e-9)))


def summ(R, label):
    A = {k: np.array([r[k] for r in R], float) for k in R[0]}
    vib = A['ext'] > 20
    out = dict(n=len(R), share=float(vib.mean()))
    for k in ('ext', 'delay', 'rate', 'rate_sd', 'ext_cv'):
        out[k] = float(np.nanmedian(A[k][vib])) if vib.any() else np.nan
        out[k + '_iqr'] = [float(np.nanpercentile(A[k][vib], 25)), float(np.nanpercentile(A[k][vib], 75))] if vib.any() else None
    bins = [(0.7, 1.0), (1.0, 1.5), (1.5, 9)]
    out['share_by_dur'] = [float((A['ext'][(A['dur'] >= a) & (A['dur'] < b)] > 20).mean()) if ((A['dur'] >= a) & (A['dur'] < b)).any() else np.nan for a, b in bins]
    print('%-14s n %4d  vibrato share %.2f (by length 0.7-1 / 1-1.5 / >1.5 s: %s)  extent %3.0f c (IQR %3.0f-%3.0f)  rate %.2f Hz '
          '(IQR %.2f-%.2f)  delay %.2f s (IQR %.2f-%.2f)  rate sd in-note %.2f Hz  extent cv %.2f' % (
              label, out['n'], out['share'], ' / '.join('%.2f' % v for v in out['share_by_dur']), out['ext'], *out['ext_iqr'],
              out['rate'], *out['rate_iqr'], out['delay'], *out['delay_iqr'], out['rate_sd'], out['ext_cv']))
    return out


def refs_run(sex, nmax=800):
    import refs
    R = []
    toks = [(t, k) for v in VOW for t, k in refs.find_phones([v], mode='sung', sex=sex)]
    rng = np.random.default_rng(1); rng.shuffle(toks)
    lo, hi = (70, 600) if sex == 'M' else (120, 1100)
    for tok, k in toks:
        a, b = tok['phones'][k][0], tok['phones'][k][1]
        if b - a < 0.7: continue
        try: x, sr, t0 = refs.load(tok, pad=0.0)
        except Exception: continue
        s = np.asarray(x, float)[int((a - t0) * sr):int((b - t0) * sr)]
        f = parselmouth.Sound(s, sr).to_pitch_ac(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi).selected_array['frequency']
        if (f > 0).mean() < 0.9: continue
        f = np.where(f > 0, f, np.nan); f = np.interp(np.arange(len(f)), np.where(np.isfinite(f))[0], f[np.isfinite(f)])
        r = analyse(f)
        if r: R.append(r)
        if len(R) >= nmax: break
    return R


def ours_run(d, sex):
    import soundfile as sf
    lo, hi = (70, 600) if sex == 'M' else (120, 1100); R = []
    for fn in sorted(glob.glob(os.path.join(d, '*.wav'))):
        x, sr = sf.read(fn); x = x if x.ndim == 1 else x.mean(1)
        f = parselmouth.Sound(x, sr).to_pitch_ac(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi).selected_array['frequency']
        i = 0
        while i < len(f):
            if f[i] > 0:
                j = i
                while j + 1 < len(f) and f[j + 1] > 0 and abs(np.log2(f[j + 1] / f[j])) < 0.06: j += 1
                if j - i >= 140:
                    r = analyse(f[i:j + 1])
                    if r: R.append(r)
                i = j + 1
            else: i += 1
    return R


if __name__ == '__main__':
    out = os.path.join(HERE, '..', 'research', 'runs', 'd37'); os.makedirs(out, exist_ok=True)
    if sys.argv[1] == 'ours':
        R = ours_run(sys.argv[2], sys.argv[3]); S = summ(R, os.path.basename(os.path.normpath(sys.argv[2])))
    else:
        R = refs_run(sys.argv[1]); S = summ(R, 'library ' + sys.argv[1])
        json.dump(S, open(os.path.join(out, 'vib_refs_%s.json' % sys.argv[1]), 'w'), indent=1)
