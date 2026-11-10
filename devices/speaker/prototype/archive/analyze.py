"""Compare real singing recordings with our synthetic renders on naturalness measures."""
import os, json, numpy as np
import parselmouth
from parselmouth.praat import call
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, welch

H = os.path.dirname(os.path.abspath(__file__))
SR = 44100
files = {
    'REAL male (Carnatic, vignesh)': ('real/vignesh.wav', 75, 500),
    'REAL female (singing-female)': ('real/singing-female.wav', 150, 900),
    'REAL soprano E4 note': ('real/soprano-E4.wav', 200, 600),
    'SYN v1 baritone (full song)': ('out/dry.npy', 75, 500),
    'SYN v2 baritone': ('out/dry_baritone.npy', 75, 500),
    'SYN v2 woman': ('out/dry_woman.npy', 150, 900),
}


def load(p):
    p = os.path.join(H, p)
    if p.endswith('.npy'):
        x = np.load(p).astype(float)
    else:
        sr, x = wavfile.read(p); x = x.astype(float)
        if x.ndim > 1: x = x.mean(1)
    x = x / (np.max(np.abs(x)) + 1e-12)
    nz = np.nonzero(np.abs(x) > 1e-4)[0]
    return x[nz[0]:nz[-1]] if len(nz) else x


def stable_runs(f0, hop, min_len=0.25):
    """voiced stretches where pitch stays within +-60 cents of a running median (notes)."""
    cents = 1200 * np.log2(np.where(f0 > 0, f0, np.nan) / 55.0)
    runs, i, n = [], 0, len(f0)
    while i < n:
        if np.isnan(cents[i]):
            i += 1; continue
        j = i
        while j + 1 < n and not np.isnan(cents[j + 1]) and abs(cents[j + 1] - np.nanmedian(cents[i:j + 1])) < 80:
            j += 1
        if (j - i + 1) * hop >= min_len:
            runs.append((i, j + 1))
        i = j + 1
    return runs, cents


def band_rms(sig, fs, lo, hi):
    f, p = welch(sig, fs=fs, nperseg=min(len(sig), 256))
    m = (f >= lo) & (f < hi)
    return float(np.sqrt(np.sum(p[m]) * (f[1] - f[0])))


res = {}
for name, (path, fmin, fmax) in files.items():
    x = load(path)
    snd = parselmouth.Sound(x, SR)
    pitch = snd.to_pitch_ac(time_step=0.005, pitch_floor=fmin, pitch_ceiling=fmax)
    f0 = pitch.selected_array['frequency']
    hop = 0.005
    runs, cents = stable_runs(f0, hop)
    fs_c = 1 / hop
    drift, vib, fine, vib_rates, vib_ext = [], [], [], [], []
    for a, b in runs:
        c = cents[a:b]
        c = c - np.polyval(np.polyfit(np.arange(len(c)), c, 1), np.arange(len(c)))   # detrend
        if len(c) < 60:
            continue
        drift.append(band_rms(c, fs_c, 0.3, 3.5))
        vib.append(band_rms(c, fs_c, 3.5, 9))
        fine.append(band_rms(c, fs_c, 9, 40))
        # vibrato cycle stats from zero crossings of band-passed contour
        if len(c) > 120:
            bp = sosfiltfilt(butter(2, [3.5, 9], 'band', fs=fs_c, output='sos'), c)
            zc = np.nonzero(np.diff(np.sign(bp)) > 0)[0]
            if len(zc) > 3:
                per = np.diff(zc) * hop
                vib_rates += list(1 / per)
                for k in range(len(zc) - 1):
                    seg = bp[zc[k]:zc[k + 1]]
                    vib_ext.append((seg.max() - seg.min()) / 2)
    pp = call(snd, 'To PointProcess (periodic, cc)', fmin, fmax)
    jit = call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3) * 100
    shim = call([snd, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100
    harm = snd.to_harmonicity_cc(0.01, fmin, 0.1, 1.0)
    hv = harm.values[harm.values > -100]
    # amplitude envelope micro-fluctuation on stable runs (10 ms RMS, detrended), in dB
    amp_fl = []
    for a, b in runs:
        s0, s1 = int(a * hop * SR), int(b * hop * SR)
        seg = x[s0:s1]
        fr = len(seg) // 441
        if fr < 25:
            continue
        r = 20 * np.log10(np.sqrt(np.mean(seg[:fr * 441].reshape(fr, 441) ** 2, 1)) + 1e-9)
        r = r - np.polyval(np.polyfit(np.arange(fr), r, 2), np.arange(fr))
        amp_fl.append(np.std(r))
    # spectral balance over time: high (2-5k) vs low (0-1k) band per 20 ms frame, voiced only
    fr_len = 882
    nfr = len(x) // fr_len
    X = np.abs(np.fft.rfft(x[:nfr * fr_len].reshape(nfr, fr_len) * np.hanning(fr_len), axis=1)) ** 2
    fq = np.fft.rfftfreq(fr_len, 1 / SR)
    lo = X[:, (fq > 60) & (fq < 1000)].sum(1); hi = X[:, (fq > 2000) & (fq < 5000)].sum(1)
    vh = X[:, (fq > 5000) & (fq < 10000)].sum(1)
    tot = 10 * np.log10(X.sum(1) + 1e-12)
    voiced = tot > tot.max() - 30
    tilt = 10 * np.log10(hi[voiced] / lo[voiced])
    air = 10 * np.log10(vh[voiced] / (X[voiced].sum(1)))
    corr = float(np.corrcoef(tot[voiced], tilt)[0, 1]) if voiced.sum() > 5 else float('nan')
    # formant steadiness inside sustained runs
    fm = snd.to_formant_burg(0.005, 5, 5500 if 'female' in name or 'woman' in name or 'soprano' in name else 5000)
    f1s, f2s = [], []
    for a, b in runs:
        ts = np.arange(a, b)[::4] * hop + pitch.xs()[0] - 0.0
        v1 = np.array([fm.get_value_at_time(1, t) for t in ts]); v2 = np.array([fm.get_value_at_time(2, t) for t in ts])
        if np.sum(np.isfinite(v1)) > 10:
            f1s.append(np.nanstd(v1) / np.nanmean(v1) * 100); f2s.append(np.nanstd(v2) / np.nanmean(v2) * 100)
    res[name] = dict(
        dur=round(len(x) / SR, 1), notes=len(runs),
        drift_c=round(np.mean(drift), 1) if drift else None,
        vib_c=round(np.mean(vib), 1) if vib else None,
        fine_c=round(np.mean(fine), 2) if fine else None,
        vib_rate=(round(np.median(vib_rates), 2), round(np.std(vib_rates) / np.mean(vib_rates) * 100, 1)) if vib_rates else None,
        vib_ext=(round(np.median(vib_ext), 1), round(np.std(vib_ext) / np.mean(vib_ext) * 100, 1)) if vib_ext else None,
        jitter=round(jit, 2), shimmer=round(shim, 2), hnr=round(float(np.mean(hv)), 1),
        amp_fluct_db=round(float(np.mean(amp_fl)), 2) if amp_fl else None,
        tilt_db=(round(float(np.median(tilt)), 1), round(float(np.std(tilt)), 1)),
        air_db=round(float(np.median(air)), 1), loud_tilt_corr=round(corr, 2),
        f1_cv=round(float(np.mean(f1s)), 1) if f1s else None, f2_cv=round(float(np.mean(f2s)), 1) if f2s else None,
    )
    print(name, res[name], flush=True)
json.dump(res, open(os.path.join(H, 'out', 'compare.json'), 'w'), indent=1)
