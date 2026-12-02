"""The ear's pitch tracker, our own code (2026-12-02; replaces praat-parselmouth, GPL, on the render path).

The method is Boersma's (1993): "Accurate short-term analysis of the fundamental frequency and the harmonics-to-noise
ratio of a sampled sound", IFA Proceedings 17, 97-110. Per frame: a Hanning-windowed stretch of 3 longest periods,
its local mean removed; the autocorrelation (via the power spectrum) divided by the window's own autocorrelation;
its maxima are the pitch candidates (strength = the normalised autocorrelation there, found by sin(x)/x interpolation
and Brent's search), plus a voiceless candidate; then a Viterbi path through the frames with costs for octave jumps
and for voiced / unvoiced changes. The settings are the published standard ones (3 periods per window, 15 candidates,
silence 0.03, voicing 0.45, octave cost 0.01, octave jump 0.35, voiced / unvoiced 0.14), which are also Praat's
"To Pitch" defaults, so the ear hears what it heard before: pitch_check() compares frame by frame with Praat where
parselmouth is installed (the research machine only; never in the device).

    xs, f = to_pitch(x, sr, time_step, floor, ceiling)    # frame times (s), frequency per frame (Hz, 0 = unvoiced)
"""
import math
import numpy as np
import numba as nb

PERIODS = 3.0
MAX_CAND = 15
SILENCE, VOICING, OCT_COST, OCT_JUMP, VUV_COST = 0.03, 0.45, 0.01, 0.35, 0.14
_GOLDEN = 1.0 - 0.6180339887498948482
_SQRT_EPS = math.sqrt(1.1102230246251565e-16)


@nb.njit(cache=True)
def _sinc_interp(y, x, max_depth):
    """sin(x)/x interpolation of y (0-based here; x in the same 0-based units), with a raised-cosine taper over
    max_depth samples each side (Boersma 1993, eq. for the interpolation of the autocorrelation)"""
    n = y.shape[0]
    if x > n - 1:
        return y[n - 1]
    if x < 0:
        return y[0]
    ml = int(math.floor(x))
    if x == ml:
        return y[ml]
    mr = ml + 1
    # max_depth limited by the ends (1-based: midright - 1 and nx - midleft)
    if max_depth > mr:
        max_depth = mr
    if max_depth > n - 1 - ml:
        max_depth = n - 1 - ml
    if max_depth <= 0:
        return y[int(round(x))]
    if max_depth == 1:
        return y[ml] + (x - ml) * (y[mr] - y[ml])
    if max_depth == 2:
        yl = y[ml]; yr = y[mr]
        dyl = 0.5 * (yr - y[ml - 1]); dyr = 0.5 * (y[mr + 1] - yl)
        fil = x - ml; fir = mr - x
        return yl * fir + yr * fil - fil * fir * (0.5 * (dyr - dyl) + (fil - 0.5) * (dyl + dyr - (yr - yl)))
    left = mr - max_depth
    right = ml + max_depth
    result = 0.0
    a = math.pi * (x - ml)
    halfsina = 0.5 * math.sin(a)
    aa = a / (x - left + 1); daa = math.pi / (x - left + 1)
    cosaa = math.cos(aa); sinaa = math.sin(aa); cosdaa = math.cos(daa); sindaa = math.sin(daa)
    for ix in range(ml, left - 1, -1):
        d = halfsina / a * (1.0 + cosaa)
        result += y[ix] * d
        a += math.pi
        h = cosaa * cosdaa - sinaa * sindaa
        sinaa = cosaa * sindaa + sinaa * cosdaa
        cosaa = h
        halfsina = -halfsina
    a = math.pi * (mr - x)
    halfsina = 0.5 * math.sin(a)
    aa = a / (right - x + 1); daa = math.pi / (right - x + 1)
    cosaa = math.cos(aa); sinaa = math.sin(aa); cosdaa = math.cos(daa); sindaa = math.sin(daa)
    for ix in range(mr, right + 1):
        d = halfsina / a * (1.0 + cosaa)
        result += y[ix] * d
        a += math.pi
        h = cosaa * cosdaa - sinaa * sindaa
        sinaa = cosaa * sindaa + sinaa * cosdaa
        cosaa = h
        halfsina = -halfsina
    return result


@nb.njit(cache=True)
def _brent_max(y, a, b, depth, tol):
    """the maximum of the interpolated y between a and b (Brent 1973, golden section + parabolic steps) -> (x, value)"""
    v = a + _GOLDEN * (b - a)
    fv = -_sinc_interp(y, v, depth)
    x = v; w = v; fx = fv; fw = fv
    for _ in range(60):
        mid = 0.5 * (a + b)
        tol_act = _SQRT_EPS * abs(x) + tol / 3.0
        if abs(x - mid) + 0.5 * (b - a) <= 2.0 * tol_act:
            return x, -fx
        new_step = _GOLDEN * ((b - x) if x < mid else (a - x))
        if abs(x - w) >= tol_act:
            t = (x - w) * (fx - fv)
            q = (x - v) * (fx - fw)
            p = (x - v) * q - (x - w) * t
            q = 2.0 * (q - t)
            if q > 0.0:
                p = -p
            else:
                q = -q
            if abs(p) < abs(new_step * q) and p > q * (a - x + 2.0 * tol_act) and p < q * (b - x - 2.0 * tol_act):
                new_step = p / q
        if abs(new_step) < tol_act:
            new_step = tol_act if new_step > 0.0 else -tol_act
        t = x + new_step
        ft = -_sinc_interp(y, t, depth)
        if ft <= fx:
            if t < x:
                b = x
            else:
                a = x
            v = w; w = x; x = t
            fv = fw; fw = fx; fx = ft
        else:
            if t < x:
                a = t
            else:
                b = t
            if ft <= fw or w == x:
                v = w; w = t; fv = fw; fw = ft
            elif ft <= fv or v == x or v == w:
                v = t; fv = ft
    return x, -fx


@nb.njit(cache=True)
def _candidates(acs, ac0, windowR, sr, floor, max_lag, bix, intensity, F, S):
    """per frame: the normalised autocorrelation's maxima -> candidates F, S (column 0: voiceless)"""
    nfr = acs.shape[0]
    r = np.empty(2 * bix + 1)
    imax = np.zeros(MAX_CAND, np.int64)
    ncand = np.ones(nfr, np.int64)
    for k in range(nfr):
        F[k, 0] = 0.0; S[k, 0] = 0.0
        if intensity[k] == 0.0:
            continue
        # r[lag] for lag -bix..bix, stored at lag + bix
        r[bix] = 1.0
        for i in range(1, bix + 1):
            v = acs[k, i] / (ac0[k] * windowR[i])
            r[bix + i] = v; r[bix - i] = v
        nc = 1
        for i in range(2, min(max_lag, bix)):
            ri = r[bix + i]; rm = r[bix + i - 1]; rp = r[bix + i + 1]
            if ri > 0.5 * VOICING and ri > rm and ri >= rp:
                dr = 0.5 * (rp - rm); d2r = 2.0 * ri - rm - rp
                fq = sr / (i + dr / d2r)
                st = _sinc_interp(r, sr / fq + bix, 30)
                if st > 1.0:
                    st = 1.0 / st
                place = -1
                if nc < MAX_CAND:
                    place = nc; nc += 1
                else:
                    weakest = 2.0
                    for iw in range(1, MAX_CAND):
                        ls = S[k, iw] - OCT_COST * math.log2(floor / F[k, iw])
                        if ls < weakest:
                            weakest = ls; place = iw
                    if st - OCT_COST * math.log2(floor / fq) <= weakest:
                        place = -1
                if place >= 0:
                    F[k, place] = fq; S[k, place] = st; imax[place] = i
        # the second pass: Brent's search on the sin(x)/x interpolation (depth 70; 700 above 0.3 x the rate)
        for c in range(1, nc):
            depth = 700 if F[k, c] > 0.3 * sr else 70
            ix = imax[c] + bix
            if ix <= 0:
                xm = 0.0; ym = r[0]
            elif ix >= 2 * bix:
                xm = 2.0 * bix; ym = r[2 * bix]
            else:
                xm, ym = _brent_max(r, ix - 1.0, ix + 1.0, depth, 1e-10)
            F[k, c] = sr / (xm - bix)
            if ym > 1.0:
                ym = 1.0 / ym
            S[k, c] = ym
        ncand[k] = nc
    return ncand


@nb.njit(cache=True)
def _path(F, S, ncand, intensity, ceiling, dt):
    """the Viterbi path (octave jumps and voicing changes cost; the costs scaled to a 10 ms step) -> frequency per frame"""
    nfr = F.shape[0]
    corr = 0.01 / dt
    jump = OCT_JUMP * corr; vuv = VUV_COST * corr
    delta = np.full((nfr, MAX_CAND), -1e300)
    psi = np.zeros((nfr, MAX_CAND), np.int64)
    for k in range(nfr):
        us = 2.0 - intensity[k] / (SILENCE / (1.0 + VOICING))
        us = VOICING + (us if us > 0.0 else 0.0)
        for c in range(ncand[k]):
            f = F[k, c]
            voiced = f > 0.0 and f < ceiling
            delta[k, c] = S[k, c] - OCT_COST * math.log2(ceiling / f) if voiced else us
    for k in range(1, nfr):
        for c2 in range(ncand[k]):
            f2 = F[k, c2]; v2 = f2 > 0.0 and f2 < ceiling
            best = -1e30; place = 0
            for c1 in range(ncand[k - 1]):
                f1 = F[k - 1, c1]; v1 = f1 > 0.0 and f1 < ceiling
                if not v2:
                    tc = 0.0 if not v1 else vuv
                elif not v1:
                    tc = vuv
                else:
                    tc = jump * abs(math.log2(f1 / f2))
                val = delta[k - 1, c1] - tc + delta[k, c2]
                if val > best:
                    best = val; place = c1
            delta[k, c2] = best
            psi[k, c2] = place
    out = np.zeros(nfr)
    place = 0; best = delta[nfr - 1, 0]
    for c in range(1, ncand[nfr - 1]):
        if delta[nfr - 1, c] > best:
            best = delta[nfr - 1, c]; place = c
    for k in range(nfr - 1, -1, -1):
        out[k] = F[k, place]
        # Praat swaps the chosen candidate into first place; the frequency reported is that candidate's
        place = psi[k, place]
    return out


def to_pitch(x, sr, time_step, floor, ceiling):
    """x: the sound (1-D), sr: its rate -> (frame times in s, frequency per frame in Hz; 0 = unvoiced). Frames are
    fitted symmetrically into the sound (the first frame's centre at half the leftover), as in Boersma's program."""
    x = np.asarray(x, float); n = len(x); dx = 1.0 / sr
    nsamp_period = int(math.floor(sr / floor)); half_period = nsamp_period // 2 + 1
    ceiling = min(ceiling, 0.5 * sr)
    dt_window = PERIODS / floor
    nsamp_window = int(math.floor(dt_window / dx)); half_window = nsamp_window // 2 - 1
    if half_window < 2:
        raise ValueError("analysis window too short")
    nsamp_window = half_window * 2
    max_lag = min(int(math.floor(nsamp_window / PERIODS)) + 2, nsamp_window)
    dur = n * dx
    if dt_window > dur:
        raise ValueError("the sound is shorter than the analysis window")
    nfr = int(math.floor((dur - dt_window) / time_step)) + 1
    t1 = 0.5 * dur - 0.5 * nfr * time_step + 0.5 * time_step
    xs = t1 + np.arange(nfr) * time_step
    gpeak = np.abs(x - x.mean()).max() if n else 0.0
    if gpeak == 0.0:
        return xs, np.zeros(nfr)
    interp_depth = 0.5
    nfft = 1
    while nfft < nsamp_window * (1 + interp_depth):
        nfft *= 2
    i = np.arange(1, nsamp_window + 1)
    window = 0.5 - 0.5 * np.cos(i * 2 * np.pi / (nsamp_window + 1))
    wr = np.fft.irfft(np.abs(np.fft.rfft(window, nfft)) ** 2, nfft)
    windowR = wr / wr[0]
    bix = int(math.floor(nsamp_window * interp_depth))
    # the frames (Praat's 1-based sample indices -> 0-based here)
    left = np.floor((xs - 0.5 * dx) / dx).astype(np.int64)          # 0-based low index (Sampled_xToLowIndex - 1)
    right = left + 1
    cs = np.r_[0.0, np.cumsum(x)]
    mean = (cs[left + nsamp_period + 1] - cs[right - nsamp_period]) / (2 * nsamp_period)
    start = left - half_window + 1     # the window's first sample (matched to Praat exactly: per-frame peaks equal to 1e-16)
    idx = start[:, None] + np.arange(nsamp_window)[None, :]
    frames = (x[idx] - mean[:, None]) * window[None, :]
    lo = max(1, half_window + 1 - half_period) - 1; hi = min(half_window + half_period, nsamp_window)
    lpeak = np.abs(frames[:, lo:hi]).max(1)
    intensity = np.minimum(lpeak / gpeak, 1.0)
    acs = np.fft.irfft(np.abs(np.fft.rfft(frames, nfft, axis=1)) ** 2, nfft, axis=1)
    ac0 = acs[:, 0].copy()
    F = np.zeros((nfr, MAX_CAND)); S = np.zeros((nfr, MAX_CAND))
    ncand = _candidates(acs, ac0, windowR, float(sr), float(floor), max_lag, bix, intensity, F, S)
    return xs, _path(F, S, ncand, intensity, float(ceiling), float(time_step))


def pitch_check(paths=None, cases=((0.01, 70, 500), (1 / 120.0, 40, 400), (0.005, 60, 700))):
    """ours vs Praat (parselmouth) frame by frame: -> list of (file, settings, frames, frames whose voicing differs,
    largest frequency difference in cents among frames voiced in both)"""
    import glob
    import parselmouth
    from scipy.io import wavfile
    paths = paths or sorted(glob.glob('/tmp/pn/*.wav'))
    res = []
    for p in paths:
        sr, y = wavfile.read(p)
        y = y.astype(float); y = y.mean(1) if y.ndim > 1 else y
        y /= max(1.0, np.abs(y).max())
        for ts, lo, hi in cases:
            P = parselmouth.Sound(y, sr).to_pitch(time_step=ts, pitch_floor=lo, pitch_ceiling=hi)
            fp = P.selected_array['frequency']
            xs, fo = to_pitch(y, sr, ts, lo, hi)
            assert len(xs) == len(fp) and np.allclose(xs, P.xs(), atol=1e-9), (p, len(xs), len(fp))
            vb = (fp > 0) & (fo > 0)
            cents = np.abs(1200 * np.log2(fo[vb] / fp[vb])).max() if vb.any() else 0.0
            res.append((p.split('/')[-1], (ts, lo, hi), len(fp), int(((fp > 0) != (fo > 0)).sum()), float(cents)))
    return res


if __name__ == '__main__':
    import sys
    for r in pitch_check(sys.argv[1:] or None):
        print("%-40s %-22s frames %5d  voicing differs %3d  max diff %.2e cents" % r)
