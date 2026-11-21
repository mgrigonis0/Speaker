"""d36: "organic" — the cycle-to-cycle and slow variation of sung vowels, real singers vs ours.
Per segment (the middle 70 % of a sung vowel, >= 0.25 s; parselmouth / Praat measures):
  jit    local jitter, %              shim   local shimmer, dB          hnr   harmonics-to-noise (cc), dB
  sd     sd of cents around a 50 ms running median (fast wobble)
  drift  sd of the 50 ms median track after removing its line fit and any 4-8 Hz vibrato (slow wander), cents
  vib    vibrato extent (half peak-to-peak of the 4-8 Hz component, cents) and rate (Hz), segments >= 0.5 s only
  amod   sd of the 20 ms RMS envelope in dB after a line fit (loudness flicker)
    python3 d36_organic.py refs M|F            library sung vowels
    python3 d36_organic.py wavs DIR M|F        our renders: voiced stretches >= 0.25 s (no phone labels)"""
import os, sys, json, glob
import numpy as np, parselmouth
from parselmouth.praat import call
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
VOW = ('aa', 'ae', 'ah', 'ao', 'eh', 'iy', 'uw', 'ow', 'ey', 'ay', 'ih', 'uh', 'er')


def seg_measures(x, sr, a, b, sex):
    lo, hi = (70, 600) if sex == 'M' else (120, 1100)
    m = 0.15 * (b - a); a, b = a + m, b - m
    s = x[int(a * sr):int(b * sr)]
    if len(s) < 0.2 * sr: return None
    snd = parselmouth.Sound(np.asarray(s, float), sr)
    P = snd.to_pitch_ac(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi)
    f = P.selected_array['frequency']
    if (f > 0).mean() < 0.8: return None
    pp = call(snd, 'To PointProcess (periodic, cc)', lo, hi)
    jit = call(pp, 'Get jitter (local)', 0, 0, 1 / hi, 1 / lo, 1.3) * 100
    shim = call([snd, pp], 'Get shimmer (local_dB)', 0, 0, 1 / hi, 1 / lo, 1.3, 1.6)
    hnr = call(snd.to_harmonicity_cc(0.01, lo, 0.1, 1.0), 'Get mean', 0, 0)
    c = 1200 * np.log2(f[f > 0] / 440.0); n = len(c)
    med = np.array([np.median(c[max(0, i - 5):i + 6]) for i in range(n)])
    sd = float(np.std(c - med))
    t = np.arange(n) * 0.005
    res = med - np.polyval(np.polyfit(t, med, 1), t)
    vib_ext = vib_rate = np.nan; slow = res
    if n * 0.005 >= 0.5:
        F = np.fft.rfft(res * np.hanning(n), 8192); fr = np.fft.rfftfreq(8192, 0.005)
        band = (fr >= 4) & (fr <= 8)
        k = np.argmax(np.abs(F[band])); vib_rate = float(fr[band][k])
        # 4-8 Hz component by FFT masking
        G = np.fft.rfft(res); fg = np.fft.rfftfreq(n, 0.005); G2 = G.copy(); G2[(fg < 3.5) | (fg > 8.5)] = 0
        v = np.fft.irfft(G2, n); vib_ext = float(np.percentile(v, 95) - np.percentile(v, 5)) / 2
        slow = res - v
    drift = float(np.std(slow))
    e = np.array([np.sqrt(np.mean(s[i:i + int(0.02 * sr)] ** 2) + 1e-12) for i in range(0, len(s) - int(0.02 * sr), int(0.01 * sr))])
    ed = 20 * np.log10(e); te = np.arange(len(ed))
    amod = float(np.std(ed - np.polyval(np.polyfit(te, ed, 1), te)))
    return dict(jit=jit, shim=shim, hnr=hnr, sd=sd, drift=drift, vib=vib_ext, rate=vib_rate, amod=amod, dur=b - a)


def summ(rows, label):
    A = {k: np.array([r[k] for r in rows], float) for k in rows[0]}
    out = {k: float(np.nanmedian(A[k])) for k in A}; out['n'] = len(rows)
    out['vib_share'] = float(np.nanmean(A['vib'] > 15)) if np.isfinite(A['vib']).any() else np.nan
    print('%-22s n %3d  jitter %.2f %%  shimmer %.2f dB  HNR %4.1f dB  sd %4.1f c  drift %4.1f c  vib %4.0f c @ %.1f Hz '
          '(share >15 c %.2f)  amod %.2f dB' % (label, out['n'], out['jit'], out['shim'], out['hnr'], out['sd'], out['drift'],
                                                 out['vib'], out['rate'], out['vib_share'], out['amod']))
    return out


def refs_run(sex, nmax=300):
    import refs
    rows = []
    toks = [(t, k) for v in VOW for t, k in refs.find_phones([v], mode='sung', sex=sex)]
    rng = np.random.default_rng(0); rng.shuffle(toks)
    for tok, k in toks:
        a, b = tok['phones'][k][0], tok['phones'][k][1]
        if b - a < 0.3: continue
        try: x, sr, t0 = refs.load(tok, pad=0.0)
        except Exception: continue
        r = seg_measures(np.asarray(x, float), sr, a - t0, b - t0, sex)
        if r: rows.append(r)
        if len(rows) >= nmax: break
    return rows


def voiced_stretches(x, sr, sex, min_dur=0.3):
    lo, hi = (70, 600) if sex == 'M' else (120, 1100)
    P = parselmouth.Sound(np.asarray(x, float), sr).to_pitch_ac(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi)
    f = P.selected_array['frequency']; t = P.xs(); out = []; i = 0
    while i < len(f):
        if f[i] > 0:
            j = i
            while j + 1 < len(f) and f[j + 1] > 0 and abs(np.log2(f[j + 1] / f[j])) < 0.1: j += 1   # split at note changes
            if t[j] - t[i] >= min_dur: out.append((t[i], t[j]))
            i = j + 1
        else: i += 1
    return out


def wavs_run(d, sex):
    import soundfile as sf
    rows = []
    for fn in sorted(glob.glob(os.path.join(d, '*.wav'))):
        x, sr = sf.read(fn)
        if x.ndim > 1: x = x.mean(1)
        for a, b in voiced_stretches(x, sr, sex):
            r = seg_measures(x, sr, a, b, sex)
            if r: rows.append(r)
    return rows


if __name__ == '__main__':
    out = os.path.join(HERE, '..', 'research', 'runs', 'd36'); os.makedirs(out, exist_ok=True)
    if sys.argv[1] == 'refs':
        sex = sys.argv[2]; rows = refs_run(sex); R = summ(rows, 'refs %s' % sex); tag = 'refs_' + sex
    else:
        d, sex = sys.argv[2], sys.argv[3]; rows = wavs_run(d, sex); tag = os.path.basename(os.path.normpath(d))
        R = summ(rows, tag)
    json.dump(dict(summary=R, rows=rows), open(os.path.join(out, 'organic_%s.json' % tag), 'w'), indent=1, default=float)
