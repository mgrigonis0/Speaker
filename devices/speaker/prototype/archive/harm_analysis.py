"""Harmonic-level analysis: mini instabilities, body movement with pitch, noise between harmonics.

For every steady note (perf_analysis.notes), a pitch-synchronous FFT (Hann, 6 periods of the note's median
F0, 5 ms hop, 8x zero-pad) tracks each harmonic k (k*F0 < 8 kHz): frequency and level by parabolic peak
interpolation in dB. Between harmonics, the "gap" level is the mean power in ((k+0.35)F0, (k+0.65)F0).

Measures, per harmonic-frequency band (0-1, 1-2, 2-4, 4-8 kHz):
  flicker_vib_db   RMS level movement of a harmonic at vibrato rate (3.5-9 Hz)
  flicker_fast_db  RMS level movement at 10-20 Hz (mini instability)
  flicker_resid_db the 10-20 Hz flicker left after removing what the pitch track explains (regression on the
                   10-20 Hz parts of cents, cents^2 and |d cents|): vibrato harmonics and pitch flutter through
                   the body are taken out, so this is source/tract instability itself
  resid_coherence  fast_coherence of that residual
  fast_coherence   mean correlation of the 10-20 Hz movement between harmonics in the band
                   (1 = all move together = source; 0 = each on its own)
  offphase         how far each harmonic's vibrato-rate level movement is from being in phase or anti-phase
                   with pitch (mean |sin|): a fixed body gives 0; a body/source that moves with a lag gives > 0
  slope_ratio      the level-vs-frequency slope a harmonic shows while vibrato sweeps it, divided by the slope
                   of the note's average envelope at that frequency: 1 = fixed body; < 1 = the resonances
                   follow the pitch; > 1 = steeper than the body explains
  gap_depth_db     harmonic peak minus gap level (how clean the lines are)
  gap_fast_db      RMS 10-20 Hz movement of the gap (noise) level
  gap_vs_harm_corr correlation of gap level with harmonic level, slow (<3 Hz) and vibrato-rate

Controls:
  "ideal" copy of each real clip = the same F0 track (sample-accurate), each harmonic's level read from a FIXED
  envelope (the clip's average) at its instantaneous frequency, no noise, no source change. What this copy shows
  is what pure vibrato through a fixed body + the analysis itself produce. Real minus ideal = real instability.
  "+wet+mp3" = the real clip through the reverb + mp3 our renders carry (bias of measuring ours from the mp3).

Run from prototype/:  python3 harm_analysis.py  ->  ../renders/harm_analysis.json
"""
import os, json
import numpy as np
from scipy.signal import hilbert
import perf_analysis as P

SR = P.SR
HOP = 220                   # 5 ms
FRH = SR / HOP
BANDS = [(0, 1000), (1000, 2000), (2000, 4000), (4000, 8000)]


def bp(y, lo, hi):
    from scipy.signal import butter, sosfiltfilt
    if hi is None:
        sos = butter(2, lo, 'high', fs=FRH, output='sos')
    elif lo is None:
        sos = butter(2, hi, 'low', fs=FRH, output='sos')
    else:
        sos = butter(2, [lo, hi], 'band', fs=FRH, output='sos')
    return sosfiltfilt(sos, y - np.mean(y), padlen=min(len(y) - 1, 30))


def f0_at(ft, t):
    """F0 (Hz) at times t (s) from the 10 ms perf_analysis track (linear interp in cents over voiced frames)."""
    f0 = ft['f0']; tf = (np.arange(len(f0)) * P.HOP + P.WIN / 2) / SR
    v = f0 > 0
    c = np.interp(t, tf[v], 1200 * np.log2(f0[v] / 440))
    return 440 * 2 ** (c / 1200)


def track_note(x, ft, a, b):
    """Harmonic tracks for one note (perf frames a..b). Returns dict of arrays [frames, K]."""
    t0 = (a * P.HOP + P.WIN / 2) / SR; t1 = (b * P.HOP + P.WIN / 2) / SR
    fmed = np.median(ft['f0'][a:b])
    N = int(round(6 * SR / fmed)); N += N % 2
    K = int(8000 // fmed)
    win = np.hanning(N); NF = 8 * N
    fq = np.fft.rfftfreq(NF, 1 / SR)
    centers = np.arange(int(t0 * SR) + N // 2, int(t1 * SR) - N // 2, HOP)
    tc = centers / SR
    f0t = f0_at(ft, tc)
    amp = np.full((len(tc), K), np.nan); frq = np.full((len(tc), K), np.nan); gap = np.full((len(tc), K), np.nan)
    df = fq[1]
    ks = np.arange(1, K + 1)
    for i, c in enumerate(centers):
        seg = x[c - N // 2:c + N // 2]
        if len(seg) < N or np.sum(seg ** 2) < 1e-10 * N:      # outside the clip or digital silence
            continue
        S = 10 * np.log10(np.abs(np.fft.rfft(seg * win, NF)) ** 2 + 1e-20)
        f = f0t[i]
        lo = ((ks - 0.25) * f / df).astype(int); hi = ((ks + 0.25) * f / df).astype(int)
        ok = hi + 1 < len(S)
        w = int(np.max(hi[ok] - lo[ok])) if ok.any() else 0
        if w <= 0:
            continue
        cand = lo[ok, None] + np.arange(w)[None, :]
        seg_s = np.where(cand < hi[ok, None], S[np.minimum(cand, len(S) - 2)], -np.inf)
        j = np.maximum(lo[ok] + np.argmax(seg_s, 1), 1)
        y0, y1, y2 = S[j - 1], S[j], S[j + 1]
        den = y0 - 2 * y1 + y2
        d = np.where(den != 0, 0.5 * (y0 - y2) / np.where(den != 0, den, 1), 0.0)
        d = np.clip(d, -0.5, 0.5)                               # a flat-topped peak must not extrapolate
        nk = int(ok.sum())
        amp[i, :nk] = y1 - 0.25 * (y0 - y2) * d
        frq[i, :nk] = (j + d) * df
        cs = np.concatenate([[0], np.cumsum(10 ** (S / 10))])
        g0 = ((ks + 0.35) * f / df).astype(int); g1 = ((ks + 0.65) * f / df).astype(int)
        gok = g1 < len(S)
        gap[i, gok] = 10 * np.log10((cs[g1[gok]] - cs[g0[gok]]) / np.maximum(g1[gok] - g0[gok], 1) + 1e-20)
    cents = 1200 * np.log2(f0t / 440)
    return dict(t=tc, amp=amp, frq=frq, gap=gap, cents=cents, fmed=fmed)


def ideal_copy(x, ft):
    """Same F0 track, fixed envelope (clip-average harmonic levels vs frequency), no noise."""
    n = len(x); t = np.arange(n) / SR
    f = f0_at(ft, t)
    vt = np.zeros(n)
    tf = (np.arange(len(ft['f0'])) * P.HOP + P.WIN / 2) / SR
    vt = np.interp(t, tf, ft['voiced'].astype(float)) > 0.5
    # fixed envelope: average harmonic level per frequency, measured from the clip itself
    env_f, env_a = [], []
    for a, b in P.notes(ft['f0'], ft['voiced']):
        tr = track_note(x, ft, a, b)
        env_f.append(np.nanmean(tr['frq'], 0)); env_a.append(np.nanmean(tr['amp'], 0))
    ef = np.concatenate(env_f); ea = np.concatenate(env_a)
    o = np.argsort(ef); ef, ea = ef[o], ea[o]
    ok = np.isfinite(ef) & np.isfinite(ea)
    # smooth over ~150 Hz so the envelope is a body, not a set of harmonic points
    grid = np.arange(50, 8000, 10.0)
    eg = np.interp(grid, ef[ok], ea[ok])
    eg = np.convolve(eg, np.ones(15) / 15, 'same')
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    kmax = int(8000 // f.min())
    for k in range(1, kmax + 1):
        fk = k * f
        A = 10 ** (np.interp(fk, grid, eg) / 20) * (fk < 8000)
        y += A * np.sin(k * ph)
    y *= vt
    return y / np.max(np.abs(y))


def corr(a, b):
    if len(a) < 10 or np.std(a) == 0 or np.std(b) == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def analyse(x, ft):
    per_band = {f'{lo // 1000}-{hi // 1000}k': dict(vib=[], fast=[], coh=[], offph=[], ratio=[], depth=[],
                                                     gfast=[], gcs=[], gcv=[], res=[], rcoh=[]) for lo, hi in BANDS}
    n_notes = 0
    for a, b in P.notes(ft['f0'], ft['voiced']):
        tr = track_note(x, ft, a, b)
        A, Fq, G, C = tr['amp'], tr['frq'], tr['gap'], tr['cents']
        if len(A) < 40:                                      # need >= 200 ms of 5 ms frames
            continue
        n_notes += 1
        cv = bp(C, 3.5, 9)
        has_vib = np.median(np.abs(hilbert(cv))) > 8
        menv_f = np.nanmean(Fq, 0); menv_a = np.nanmean(A, 0)
        loud = np.nanmax(menv_a)
        fast_tracks = {k: [] for k in per_band}
        res_tracks = {k: [] for k in per_band}
        # what pitch movement alone can explain at 10-20 Hz (vibrato harmonics, pitch flutter through the body):
        cz = C - np.mean(C)
        Xp = np.stack([bp(cz, 10, 20), bp(cz ** 2 - np.mean(cz ** 2), 10, 20),
                       bp(np.abs(np.gradient(cz)), 10, 20), np.ones(len(C))], 1)
        for k in range(A.shape[1]):
            ak, fk, gk = A[:, k], Fq[:, k], G[:, k]
            if not (np.isfinite(ak).all() and np.isfinite(fk).all()) or ak.min() < -150:
                continue
            if menv_a[k] < loud - 50:                       # too weak to measure
                continue
            fm = menv_f[k]
            band = next((f'{lo // 1000}-{hi // 1000}k' for lo, hi in BANDS if lo <= fm < hi), None)
            if band is None:
                continue
            d = per_band[band]
            av, af = bp(ak, 3.5, 9), bp(ak, 10, 20)
            d['vib'].append(np.std(av)); d['fast'].append(np.std(af))
            fast_tracks[band].append(af)
            beta = np.linalg.lstsq(Xp, af, rcond=None)[0]
            ar = af - Xp @ beta                                  # flicker pitch movement doesn't explain
            d['res'].append(np.std(ar)); res_tracks[band].append(ar)
            if has_vib:
                hv = hilbert(av) * np.conj(hilbert(cv))
                d['offph'].append(abs(np.sin(np.angle(np.mean(hv[10:-10])))))
                # local slope seen through vibrato vs slope of the note's average envelope
                if 0 < k < A.shape[1] - 1 and np.all(np.isfinite(menv_a[k - 1:k + 2])):
                    fv = bp(fk, 3.5, 9)
                    if np.std(fv) > 0:
                        s_loc = np.polyfit(fv, av, 1)[0]
                        s_env = (menv_a[k + 1] - menv_a[k - 1]) / (menv_f[k + 1] - menv_f[k - 1])
                        if abs(s_env) > 0.01:                 # dB/Hz; flat spots make the ratio meaningless
                            d['ratio'].append(s_loc / s_env)
            if np.isfinite(gk).all():
                d['depth'].append(np.mean(ak - gk))
                d['gfast'].append(np.std(bp(gk, 10, 20)))
                d['gcs'].append(corr(bp(gk, None, 3), bp(ak, None, 3)))
                d['gcv'].append(corr(bp(gk, 3.5, 9), bp(ak, 3.5, 9)))
        for band, tracks in fast_tracks.items():
            if len(tracks) >= 2:
                M = np.corrcoef(np.array(tracks))
                per_band[band]['coh'].append(np.mean(M[np.triu_indices(len(tracks), 1)]))
                M = np.corrcoef(np.array(res_tracks[band]))
                per_band[band]['rcoh'].append(np.mean(M[np.triu_indices(len(tracks), 1)]))
    out = {'n_notes': n_notes}
    for band, d in per_band.items():
        med = lambda v, n=2: (round(float(np.nanmedian(v)), n) if len(v) and np.isfinite(np.nanmedian(v)) else None)
        out[band] = dict(n_harm=len(d['vib']), flicker_vib_db=med(d['vib']), flicker_fast_db=med(d['fast']),
                         fast_coherence=med(d['coh']), flicker_resid_db=med(d['res']),
                         resid_coherence=med(d['rcoh']), offphase=med(d['offph']), slope_ratio=med(d['ratio']),
                         gap_depth_db=med(d['depth'], 1), gap_fast_db=med(d['gfast']),
                         gap_vs_harm_corr_slow=med(d['gcs']), gap_vs_harm_corr_vib=med(d['gcv']))
    return out


if __name__ == '__main__':
    res = {}
    for name, p, lo, hi in P.REAL:
        x = P.load_wav(os.path.join(P.HERE, p))
        ft = P.features(x, lo, hi)
        res[name] = analyse(x, ft)
        xi = ideal_copy(x, ft)
        res[name + ' IDEAL copy'] = analyse(xi, ft)                 # same F0/notes as the original
        xw = P.wet_mp3(x)
        res[name + ' +wet+mp3'] = analyse(xw, P.features(xw, lo, hi))
        print(name, 'done', flush=True)
    for name, x in P.ab_segments().items():
        if not name.startswith('tube'):
            continue
        lo, hi = P.RANGE[name.split()[-1]]
        res[name + ' (wet mp3)'] = analyse(x, P.features(x, lo, hi))
        print(name, 'done', flush=True)
    for v in ('baritone', 'woman'):                       # dry renders, when tube_ab2.py has been run here
        f = os.path.join(P.HERE, 'out', f'tube2_{v}.npy')
        if os.path.exists(f):
            x = np.load(f).astype(float); x /= np.max(np.abs(x))
            res[f'tube v2 {v} (dry)'] = analyse(x, P.features(x, *P.RANGE[v]))
    json.dump(res, open(os.path.join(P.HERE, '..', 'renders', 'harm_analysis.json'), 'w'), indent=1)
    cols = ['n_harm', 'flicker_vib_db', 'flicker_fast_db', 'fast_coherence', 'offphase', 'slope_ratio',
            'gap_depth_db', 'gap_fast_db', 'gap_vs_harm_corr_slow', 'gap_vs_harm_corr_vib']
    for band in [f'{lo // 1000}-{hi // 1000}k' for lo, hi in BANDS]:
        print(f'\n== {band}   ' + ' '.join(f'{c[:13]:>13s}' for c in cols))
        for n, r in res.items():
            print(f'{n:32s}' + ' '.join(f'{str(r[band][c]):>13s}' for c in cols))
