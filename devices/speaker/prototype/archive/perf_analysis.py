"""Frame-by-frame performance analysis of real singing vs our renders (step 1 of data-driven controls).

numpy/scipy only (no Praat, no numba), so it runs anywhere.

Per 10 ms frame: F0 (YIN), level (dB), brightness (tilt = 2-5 kHz minus 0-1 kHz band level), spectral
centroid, H1-H2, F1-F3 (LPC), envelope flux. Then, per clip:
  - level <-> tilt co-variation at two time scales: swell (<3 Hz, within each note) and vibrato (3.5-9 Hz);
  - vibrato: rate, extent, and how much both change inside a note (cycle-to-cycle);
  - F0 drift below vibrato (<3 Hz) and fine fluctuation (>10 Hz), in cents;
  - vibrato-synchronous level modulation (dB) and its phase vs F0;
  - formant wander within steady vowels (F1/F2 std over 150 ms windows).

Our renders come from renders/tube2_ab_good_day.mp3 (stereo A/B with -14 dB reverb). To know what the
reverb + mp3 do to every number, the real clips are also measured after the same wet() + mp3 round trip.

Run from prototype/:  python3 perf_analysis.py   ->  ../renders/perf_analysis.json
"""
import os, sys, json, subprocess, tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, hilbert, lfilter, resample_poly, fftconvolve, get_window

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
HOP = 441                     # 10 ms
WIN = 2048                    # 46 ms
FR = SR / HOP                 # 100 frames/s


# ---------------------------------------------------------------- loading
def load_wav(p):
    sr, x = wavfile.read(p)
    x = x.astype(float)
    if x.ndim > 1:
        x = x.mean(1)
    assert sr == SR
    return x / np.max(np.abs(x))


def load_mp3(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(float) / 32768


def make_ir(sec=1.7, seed=0):
    """Same recipe as song2.make_ir (seeded noise, 5.5 kHz lowpass, 20 ms predelay)."""
    from scipy.signal import sosfilt
    rng = np.random.default_rng(seed)
    t = np.arange(int(sec * SR)) / SR
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t / (sec / 6.9))[:, None]
    ir = sosfilt(butter(1, 5500, 'low', fs=SR, output='sos'), ir, axis=0)
    ir[:int(0.02 * SR)] = 0
    return ir / np.sqrt(np.sum(ir ** 2, axis=0))


def wet_mp3(x):
    """Real clip -> same wet() as tube_ab -> 192k mp3 -> back, mid channel. Measures the A/B bias."""
    IR = make_ir()
    x = x / np.sqrt(np.mean(x ** 2))
    s = np.stack([x, x], 1) + 0.2 * np.stack([fftconvolve(x, IR[:, c])[:len(x)] for c in range(2)], 1)
    s = s / np.max(np.abs(s)) * 0.89
    with tempfile.TemporaryDirectory() as d:
        w, m = os.path.join(d, 'a.wav'), os.path.join(d, 'a.mp3')
        wavfile.write(w, SR, (s * 32767).astype(np.int16))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', w, '-b:a', '192k', m], check=True)
        y = load_mp3(m).mean(1)
    # mp3 adds encoder delay; align by cross-correlation so frames line up
    n = min(len(x), len(y))
    lag = np.argmax(np.correlate(y[:n][:SR], x[:n][:SR // 2], 'valid'))
    y = y[lag:lag + len(x)]
    return y / np.max(np.abs(y))


def ab_segments():
    """renders/tube2_ab_good_day.mp3 = [v2 bari | gap | tube2 bari | gap | v2 woman | gap | tube2 woman | gap],
    gap 0.8 s, all segments equal length."""
    y = load_mp3(os.path.join(HERE, '..', 'renders', 'tube2_ab_good_day.mp3')).mean(1)
    L = (len(y) / SR - 4 * 0.8) / 4
    out = {}
    for k, name in enumerate(['v2 formant baritone', 'tube v2 baritone', 'v2 formant woman', 'tube v2 woman']):
        a = int(k * (L + 0.8) * SR)
        s = y[a:a + int(L * SR)]
        out[name] = s / np.max(np.abs(s))
    return out


# ---------------------------------------------------------------- per-frame features
def frames(x):
    n = 1 + (len(x) - WIN) // HOP
    idx = np.arange(WIN)[None, :] + HOP * np.arange(n)[:, None]
    return x[idx]


def yin(x, lo, hi, thr=0.15):
    """YIN F0 per frame (cumulative mean normalised difference, parabolic refinement).
    Returns f0 (Hz, 0 = unvoiced) and aperiodicity (min CMND)."""
    F = frames(x)
    tmax = int(SR / lo) + 2
    tmin = int(SR / hi)
    W = WIN - tmax
    f0 = np.zeros(len(F)); ap = np.ones(len(F))
    for i, fr in enumerate(F):
        fr = fr - fr.mean()
        # difference function via FFT autocorrelation
        a = fr[:W]
        e0 = np.sum(a ** 2)
        c = np.cumsum(np.concatenate([[0], fr ** 2]))
        ee = c[np.arange(tmax) + W] - c[np.arange(tmax)]
        r = np.fft.irfft(np.fft.rfft(fr, 2 * WIN) * np.conj(np.fft.rfft(a, 2 * WIN)))[:tmax]
        d = e0 + ee - 2 * r
        d[0] = 0
        cm = d[1:] * np.arange(1, tmax) / np.maximum(np.cumsum(d[1:]), 1e-12)
        cm = np.concatenate([[1], cm])
        cand = np.nonzero(cm[tmin:] < thr)[0]
        if len(cand):
            t = cand[0] + tmin
            while t + 1 < tmax and cm[t + 1] < cm[t]:
                t += 1
        else:
            t = tmin + int(np.argmin(cm[tmin:]))
        ap[i] = cm[t]
        if 1 <= t < tmax - 1:
            den = cm[t - 1] - 2 * cm[t] + cm[t + 1]
            dt = 0.5 * (cm[t - 1] - cm[t + 1]) / den if den != 0 else 0
        else:
            dt = 0
        f0[i] = SR / (t + dt)
    return f0, ap


def lpc_formants(fr, sr=11025, order=12):
    """F1-F3 from autocorrelation LPC on a pre-emphasised, windowed frame at 11 kHz."""
    fr = lfilter([1, -0.9], 1, fr) * np.hamming(len(fr))
    r = np.correlate(fr, fr, 'full')[len(fr) - 1:len(fr) + order]
    if r[0] <= 0:
        return [np.nan] * 3
    # Levinson-Durbin
    a = np.zeros(order + 1); a[0] = 1; e = r[0]
    for i in range(1, order + 1):
        k = -(r[i] + np.dot(a[1:i], r[i - 1:0:-1])) / e
        a[1:i + 1] = a[1:i + 1] + k * a[i - 1::-1][:i]
        e *= (1 - k * k)
    roots = np.roots(a)
    roots = roots[np.imag(roots) > 0]
    f = np.angle(roots) * sr / (2 * np.pi)
    bw = -np.log(np.abs(roots)) * sr / np.pi
    f = np.sort(f[(f > 200) & (bw < 400)])
    return list(f[:3]) + [np.nan] * (3 - len(f[:3]))


def features(x, lo, hi):
    f0, ap = yin(x, lo, hi)
    F = frames(x) * get_window('hann', WIN)[None, :]
    S = np.abs(np.fft.rfft(F, axis=1)) ** 2
    fq = np.fft.rfftfreq(WIN, 1 / SR)

    def band(a, b):
        return 10 * np.log10(S[:, (fq >= a) & (fq < b)].sum(1) + 1e-12)

    level = band(80, 8000)
    tilt = band(2000, 5000) - band(80, 1000)
    cent = (S[:, fq < 8000] * fq[fq < 8000]).sum(1) / (S[:, fq < 8000].sum(1) + 1e-12)
    # 1/3-octave band envelope 200-8000 Hz for flux
    edges = 200 * 2 ** (np.arange(0, 16.1, 1) / 3)
    B = np.stack([10 * np.log10(S[:, (fq >= a) & (fq < b)].sum(1) + 1e-12) for a, b in zip(edges[:-1], edges[1:])], 1)
    # H1-H2 from harmonic peaks
    h12 = np.full(len(f0), np.nan)
    for i, f in enumerate(f0):
        if f > 0:
            def pk(m):
                s = (fq > m * f * 0.85) & (fq < m * f * 1.15)
                return 10 * np.log10(S[i, s].max() + 1e-12) if s.any() else np.nan
            h12[i] = pk(1) - pk(2)
    voiced = (f0 > 0) & (ap < 0.25) & (level > level.max() - 35)
    # remove isolated voiced frames
    v = voiced.copy()
    for i in range(1, len(v) - 1):
        if voiced[i] and not voiced[i - 1] and not voiced[i + 1]:
            v[i] = False
    voiced = v
    # octave errors: compare with a 150 ms median of the voiced contour, fold back whole octaves
    from scipy.ndimage import median_filter
    c = np.where(voiced, 1200 * np.log2(np.maximum(f0, 1) / 440), np.nan)
    for a, b in runs(voiced, 3):
        m = median_filter(c[a:b], size=15, mode='nearest')
        k = np.round((c[a:b] - m) / 1200)
        c[a:b] -= 1200 * k
        bad = np.abs(c[a:b] - m) > 300
        voiced[a:b][bad] = False
    f0 = np.where(voiced, 440 * 2 ** (np.nan_to_num(c) / 1200), 0)
    # formants at 11 kHz, 30 ms frames
    xd = resample_poly(x, 1, 4)
    fmt = np.full((len(f0), 3), np.nan)
    hw = int(0.015 * 11025)
    for i in np.nonzero(voiced)[0]:
        c = int((i * HOP + WIN // 2) / 4)
        if c - hw >= 0 and c + hw < len(xd):
            fmt[i] = lpc_formants(xd[c - hw:c + hw])
    return dict(f0=f0, ap=ap, level=level, tilt=tilt, cent=cent, bands=B, h12=h12, voiced=voiced, fmt=fmt)


# ---------------------------------------------------------------- statistics
def runs(mask, min_len):
    out, s = [], None
    for i, m in enumerate(np.concatenate([mask, [False]])):
        if m and s is None:
            s = i
        elif not m and s is not None:
            if i - s >= min_len:
                out.append((s, i))
            s = None
    return out


def notes(f0, voiced, glide=250.0, min_len=30):
    """Split voiced runs into steady notes: frames where the vibrato-free contour (2.5 Hz lowpass)
    moves slower than `glide` cents/s, kept if >= min_len frames."""
    out = []
    for a, b in runs(voiced, min_len):
        c = 1200 * np.log2(f0[a:b] / 440)
        s = bp(c, None, 2.5) + np.mean(c)
        steady = np.abs(np.gradient(s)) * FR < glide
        out += [(a + s0, a + s1) for s0, s1 in runs(steady, min_len)]
    return out


def bp(y, lo, hi):
    if hi is None:
        sos = butter(2, lo, 'high', fs=FR, output='sos')
    elif lo is None:
        sos = butter(2, hi, 'low', fs=FR, output='sos')
    else:
        sos = butter(2, [lo, hi], 'band', fs=FR, output='sos')
    return sosfiltfilt(sos, y - np.mean(y), padlen=min(len(y) - 1, 30))


def corr(a, b):
    a = np.asarray(a); b = np.asarray(b)
    if len(a) < 10 or np.std(a) == 0 or np.std(b) == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def slope(y, x):
    if len(x) < 10 or np.std(x) == 0:
        return None
    return float(np.polyfit(x, y, 1)[0])


def r(v, n=2):
    return None if v is None or (isinstance(v, float) and not np.isfinite(v)) else round(float(v), n)


def stats(ft):
    f0, lev, tilt, B, voiced = ft['f0'], ft['level'], ft['tilt'], ft['bands'], ft['voiced']
    res = {}
    # flux: mean |change| of the 1/3-octave envelope between consecutive voiced frames
    vv = voiced[1:] & voiced[:-1]
    dB = np.diff(B, axis=0)[vv]
    res['flux_db'] = r(np.mean(np.abs(dB)))
    res['flux_shape_db'] = r(np.mean(np.abs(dB - dB.mean(1, keepdims=True))))   # level change removed
    res['voiced_s'] = r(voiced.sum() / FR, 2)
    res['level_range_db'] = r(np.percentile(lev[voiced], 95) - np.percentile(lev[voiced], 5), 1)
    res['tilt_range_db'] = r(np.percentile(tilt[voiced], 95) - np.percentile(tilt[voiced], 5), 1)
    res['tilt_frame_std_db'] = r(np.std(np.diff(tilt)[vv]), 2)

    R = notes(f0, voiced)                # steady notes >= 300 ms (glides and melody steps cut out)
    swell_l, swell_t, vib_l, vib_t, vib_c = [], [], [], [], []
    rates, extents, rate_cv, ext_cv, drift, fine, am_db, am_phase = [], [], [], [], [], [], [], []
    swell_peak_pos, fw1, fw2 = [], [], []
    tilt_slow, shape_slow, shapes = [], [], []
    for a, b in R:
        c = 1200 * np.log2(f0[a:b] / 440)
        L, T = lev[a:b], tilt[a:b]
        n = b - a
        if n >= 40:
            sl, st = bp(L, None, 3), bp(T, None, 3)    # slow swell inside the note
            swell_l.append(sl); swell_t.append(st)
            swell_peak_pos.append(np.argmax(bp(L, None, 3)) / n)
            tilt_slow.append(np.std(st))
            Bn = B[a:b] - B[a:b].mean(1, keepdims=True)                 # spectral shape, level removed
            shape_slow.append(np.mean([np.std(bp(Bn[:, j], None, 3)) for j in range(Bn.shape[1])]))
            Ls = bp(L, None, 3) + L.mean()
            shapes.append(list(np.round(np.interp(np.linspace(0, n - 1, 11), np.arange(n), Ls) - Ls.max(), 1)))
        vc = bp(c, 3.5, 9)
        vl, vt = bp(L, 3.5, 9), bp(T, 3.5, 9)
        vib_l.append(vl); vib_t.append(vt); vib_c.append(vc)
        # vibrato only where there is one (median extent > 8 cents peak)
        env = np.abs(hilbert(vc))
        if np.median(env) > 8 and n >= 40:
            ph = np.unwrap(np.angle(hilbert(vc)))
            inst = np.diff(ph) * FR / (2 * np.pi)
            core = slice(8, n - 8)                           # drop filter edges
            ir, ie = inst[core], env[core]
            rates.append(np.median(ir)); extents.append(np.median(ie))
            # cycle-to-cycle variation: std of per-cycle mean / mean
            cyc = int(FR / max(np.median(ir), 1))
            if len(ir) > 2 * cyc:
                pr = [ir[k:k + cyc].mean() for k in range(0, len(ir) - cyc, cyc)]
                pe = [ie[k:k + cyc].mean() for k in range(0, len(ie) - cyc, cyc)]
                rate_cv.append(np.std(pr) / np.mean(pr)); ext_cv.append(np.std(pe) / np.mean(pe))
            # AM depth (dB, peak) and phase lag of level vs F0 at the vibrato rate
            am_db.append(np.median(np.abs(hilbert(vl))[core]))
            xc = np.angle(np.mean(hilbert(vl)[core] * np.conj(hilbert(vc)[core])))
            am_phase.append(np.degrees(xc))
        if n >= 40:
            drift.append(np.std(bp(c, None, 3) - np.mean(c)))
        if n >= 30:
            fine.append(np.std(bp(c, 12, None)))
        # formant wander: std of F1/F2 in 150 ms windows, then median over windows
        Fm = ft['fmt'][a:b]
        for k in range(0, n - 15, 15):
            w = Fm[k:k + 15]
            if np.isfinite(w[:, :2]).all():
                fw1.append(np.std(w[:, 0]) / np.mean(w[:, 0]) * 100)
                fw2.append(np.std(w[:, 1]) / np.mean(w[:, 1]) * 100)

    cat = lambda z: np.concatenate(z) if z else np.array([])
    SL, ST, VL, VT = cat(swell_l), cat(swell_t), cat(vib_l), cat(vib_t)
    res['swell_corr_level_tilt'] = r(corr(SL, ST))
    res['swell_slope_tilt_per_level'] = r(slope(ST, SL))
    res['vib_corr_level_tilt'] = r(corr(VL, VT))
    res['whole_corr_level_tilt'] = r(corr(lev[voiced], tilt[voiced]))
    res['swell_level_std_db'] = r(np.std(SL) if len(SL) else None)
    res['swell_tilt_std_db'] = r(np.median(tilt_slow) if tilt_slow else None)
    res['slow_shape_std_db'] = r(np.median(shape_slow) if shape_slow else None)
    res['note_level_shapes_db'] = shapes
    res['swell_peak_position'] = r(np.median(swell_peak_pos) if swell_peak_pos else None)
    res['vibrato_rate_hz'] = r(np.median(rates) if rates else None)
    res['vibrato_extent_cents'] = r(np.median(extents) if extents else None, 1)
    res['vibrato_rate_cycle_cv_pct'] = r(np.median(rate_cv) * 100 if rate_cv else None, 1)
    res['vibrato_extent_cycle_cv_pct'] = r(np.median(ext_cv) * 100 if ext_cv else None, 1)
    res['vibrato_level_am_db'] = r(np.median(am_db) if am_db else None)
    res['vibrato_level_phase_deg'] = r(np.median(am_phase) if am_phase else None, 0)
    res['drift_below3hz_cents'] = r(np.median(drift) if drift else None, 1)
    res['fine_above12hz_cents'] = r(np.median(fine) if fine else None, 1)
    res['formant_wander_F1_pct'] = r(np.median(fw1) if fw1 else None, 1)
    res['formant_wander_F2_pct'] = r(np.median(fw2) if fw2 else None, 1)
    res['n_runs'] = len(R)
    return res


REAL = [('real soprano', 'real/soprano-E4.wav', 200, 600),
        ('real female', 'real/singing-female.wav', 150, 900),
        ('real male', 'real/vignesh.wav', 75, 500)]
RANGE = {'baritone': (75, 500), 'woman': (150, 900)}

if __name__ == '__main__':
    out = {'_info': 'perf_analysis.py; 10 ms frames; "+wet+mp3" = real clip through the same reverb and mp3 as our A/B',
           'clips': {}}
    series = {}
    for name, p, lo, hi in REAL:
        x = load_wav(os.path.join(HERE, p))
        ft = features(x, lo, hi)
        out['clips'][name] = stats(ft); series[name] = ft
        out['clips'][name + ' +wet+mp3'] = stats(features(wet_mp3(x), lo, hi))
        print(name, 'done', flush=True)
    for name, x in ab_segments().items():
        lo, hi = RANGE[name.split()[-1]]
        ft = features(x, lo, hi)
        out['clips'][name + ' (wet mp3)'] = stats(ft); series[name] = ft
        print(name, 'done', flush=True)
    for v in ('baritone', 'woman'):                       # dry renders, when tube_ab2.py has been run here
        f = os.path.join(HERE, 'out', f'tube2_{v}.npy')
        if os.path.exists(f):
            x = np.load(f).astype(float); x /= np.max(np.abs(x))
            ft = features(x, *RANGE[v])
            out['clips'][f'tube v2 {v} (dry)'] = stats(ft); series[f'tube v2 {v} (dry)'] = ft
            print(v, 'dry done', flush=True)
    keys = [k for k in next(iter(out['clips'].values())).keys() if k != 'note_level_shapes_db']
    print(f'{"":30s}' + ''.join(f'{k[:14]:>15s}' for k in keys))
    for n, s in out['clips'].items():
        print(f'{n:30s}' + ''.join(f'{str(s[k]):>15s}' for k in keys))
    json.dump(out, open(os.path.join(HERE, '..', 'renders', 'perf_analysis.json'), 'w'), indent=1)
    np.savez_compressed(os.path.join(HERE, 'out', 'perf_series.npz'),
                        **{f'{n}|{k}': v for n, ft in series.items() for k, v in ft.items()})
