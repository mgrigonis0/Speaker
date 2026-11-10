"""Phase M4: consonant reference from real recordings (measurement only; no model change).

Aim (HANDOFF "Next step" 1, 2026-11-03): every consonant of NUS-48E (12 singers, sung + read, hand phone labels) measured
the same way for every token: duration, level re the neighbouring vowel, spectrum over time, envelope (closure depth,
burst / frication peak position and rise, voicing), spectral moments. Fit group = the 6 men, held-out group = the 6 women
(compared only, never used to set a number).

Input : labels $NUS_DIR/<SINGER>_<sing|read>_<song>.txt  ("t0 t1 phone", CMU ARPAbet), wavs $NUS_WAV/<same>.wav
        (tools/fetch_phase_data.sh, tools/fetch_nus_all_wavs.py). Only labels with a wav present are used.
Output: ../renders/m4_consonant_reference.json (per group x phone x position x condition statistics)
        ../renders/m4_consonant_spectra.npz   (mean spectrum per group / phone / condition, dB re the vowel, 0-11 kHz,
                                               128 bins of 86 Hz: the reference curves for the side-by-side harness)
Usage : python3 m4_consonant_reference.py [--quick N]   (--quick N: first N wavs only, for a test)

Measurement conventions (what the numbers MEAN; none of them is a model constant):
  * frames: 20 ms Hann window, 5 ms hop, 2048-point FFT; a frame's time is its centre.
  * vowel reference = the neighbouring vowel's middle 50 % (next vowel for an onset, else the previous one); levels are
    dB re that vowel's mean total power, so loudness and recording gain drop out.
  * spectrum frames = the middle 50 % of the token (fricatives, nasals, liquids, glides, h); the WHOLE token for stops
    and affricates (the burst can sit anywhere in a hand-labelled stop).
  * spectral moments (centroid, sd, skewness, kurtosis) of the power spectrum 300-11000 Hz (Jongman et al. 2000
    convention, cited from memory, not read); peak = argmax of the 5-bin-smoothed spectrum, over 100-11000 Hz (peak) and
    2000-11000 Hz (peak_hf).
  * voiced frame = normalised autocorrelation maximum > 0.5 at lags for 70-500 Hz (a measurement threshold).
  * hf = power above 2 kHz. Closure depth = lowest frame level of the token re the vowel. Burst rise = largest
    increase of the hf level over 15 ms (3 frames) that ends inside the token.
  * hand labels in singing can be unreliable (NHSS authors); tokens shorter than 2 frames (10 ms) are skipped.
"""
import os, sys, glob, json, warnings
import numpy as np
from scipy.io import wavfile
from numpy.lib.stride_tricks import sliding_window_view

warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from m1_nus_durations import MALE, FEMALE, VOW, CLS, PAUSE  # same singers, classes and pause names as M1

NUS = os.environ.get('NUS_DIR', '/home/claude/data/nus')
WAV = os.environ.get('NUS_WAV', '/home/claude/data/nus_wav')
OUT = os.path.join(HERE, '..', 'renders', 'm4_consonant_reference.json')
NPZ = os.path.join(HERE, '..', 'renders', 'm4_consonant_spectra.npz')

WIN, HOP, NFFT = 0.020, 0.005, 2048
NSP = 128                       # spectrum bins kept: 128 x 86 Hz = 0-11 kHz
BANDS = [(0, 500), (500, 2000), (2000, 4000), (4000, 8000), (8000, 11000)]
STOPS = {'p', 't', 'k', 'b', 'd', 'g', 'ch', 'jh'}
EPS = 1e-20
MAX_SHIFT = 0.03   # s; a file whose residual label shift (after the clock fix) is larger is left out (measurement gate)
PHONES = 'p t k b d g ch jh f th s sh hh v dh z zh m n ng l r w y'.split()


def read_wav(path):
    sr, x = wavfile.read(path)
    scale = float(np.iinfo(x.dtype).max) if np.issubdtype(x.dtype, np.integer) else 1.0
    x = x.astype(np.float64) / scale
    if x.ndim > 1:
        x = x.mean(1)
    return sr, x


def frames_power(x, sr):
    """Power spectrum per frame, shape (n_frames, NFFT/2+1); frame k is centred at k * HOP."""
    n = int(round(WIN * sr)); hop = int(round(HOP * sr)); pad = n // 2
    xp = np.pad(x, (pad, pad))
    nfr = 1 + (len(xp) - n) // hop
    w = np.hanning(n)
    P = np.empty((nfr, NFFT // 2 + 1), np.float32)
    for a in range(0, nfr, 2000):
        b = min(nfr, a + 2000)
        seg = sliding_window_view(xp[a * hop:(b - 1) * hop + n], n)[::hop]
        F = np.fft.rfft(seg * w, NFFT, axis=1)
        P[a:b] = F.real ** 2 + F.imag ** 2
    return P


def voiced_track(x, sr, nfr):
    """Voiced flag per frame: normalised autocorrelation maximum > 0.5 at lags of 70-500 Hz, from a 40 ms Hann window
    (the 20 ms spectrum window holds only ~2 periods of a 100 Hz male voice and under-reads voicing)."""
    n = int(round(0.040 * sr)); hop = int(round(HOP * sr)); pad = n // 2
    xp = np.pad(x, (pad, pad))
    w = np.hanning(n)
    nf = 4096                                   # >= n + longest lag, so the circular autocorrelation does not wrap
    lo, hi = int(sr / 500), int(sr / 70)
    out = np.zeros(nfr, bool)
    nfr2 = min(nfr, 1 + (len(xp) - n) // hop)
    for a in range(0, nfr2, 2000):
        b = min(nfr2, a + 2000)
        seg = sliding_window_view(xp[a * hop:(b - 1) * hop + n], n)[::hop]
        F = np.fft.rfft(seg * w, nf, axis=1)
        ac = np.fft.irfft(F.real ** 2 + F.imag ** 2, nf, axis=1)
        out[a:b] = ac[:, lo:hi].max(1) / (ac[:, 0] + EPS) > 0.5
    return out


def frame_tracks(P, sr):
    """Per-frame total level (dB), hf level (dB), frequency axis, total power."""
    f = np.arange(P.shape[1]) * sr / NFFT
    tot = P.sum(1)
    hf = P[:, f >= 2000].sum(1)
    return 10 * np.log10(tot + EPS), 10 * np.log10(hf + EPS), f, tot


def load_labels(path):
    seq = []
    for ln in open(path):
        fld = ln.split()
        if len(fld) < 3:
            continue
        t0, t1, ph = float(fld[0]), float(fld[1]), fld[2].lower().strip('012')
        if t1 - t0 <= 0:       # zero-length 'sp' marks are transparent
            continue
        seq.append((t0, t1, ph))
    return seq


def label_scale(sr):
    """NUS-48E label clock vs audio clock (measured 2026-11-03, see research/notes/m4-consonant-reference-2026-11-03.md):
    for 44.1 kHz wavs the label times run 0.227 % short of the audio (drift -0.00227 s per s, IQR -0.00229..-0.00224 over
    32 files > 60 s, 12 singers) = 44100 / 44000 - 1; the single 48 kHz wav (KENN_read_12) shows none (+0.0004).
    Label times are multiplied by this factor before any audio is cut."""
    return 44100.0 / 44000.0 if sr == 44100 else 1.0


def alignment(Ldb, seq, maxshift=0.3):
    """Residual label-to-audio shift after the clock fix: the shift of the vowel mask (labels) that best matches the
    audio level over the whole file. Returns (shift_s, correlation)."""
    mask = np.zeros(len(Ldb))
    for t0, t1, ph in seq:
        if ph in VOW:
            a, b = idx_range(t0, t1, len(Ldb)); mask[a:b] = 1
    m = mask - mask.mean(); l = Ldb - Ldb.mean()
    best, bc = 0, -9
    for s in range(-int(maxshift / HOP), int(maxshift / HOP) + 1, 2):
        A, B = (m[s:], l[:len(l) - s]) if s >= 0 else (m[:len(m) + s], l[-s:])
        c = float(np.dot(A, B) / len(A) / (m.std() * l.std() + 1e-12))
        if c > bc:
            bc, best = c, s
    return best * HOP, bc


def idx_range(t0, t1, nfr):
    """frames whose centre is in [t0, t1)."""
    a = int(np.ceil(t0 / HOP - 1e-9)); b = int(np.ceil(t1 / HOP - 1e-9))
    return max(0, a), min(nfr, b)


def moments(S, f):
    m = (f >= 300) & (f <= 11000)
    p = S[m].astype(np.float64); fr = f[m]
    s = p.sum()
    if s <= 0:
        return [np.nan] * 4
    c = (fr * p).sum() / s
    sd = np.sqrt(((fr - c) ** 2 * p).sum() / s)
    if sd <= 0:
        return [c, 0.0, np.nan, np.nan]
    return [c, sd, ((fr - c) ** 3 * p).sum() / s / sd ** 3, ((fr - c) ** 4 * p).sum() / s / sd ** 4]


def peak(S, f, lo, hi):
    k = np.convolve(S.astype(np.float64), np.ones(5) / 5, 'same')
    m = (f >= lo) & (f <= hi)
    return float(f[m][np.argmax(k[m])])


def band_db(S, f, ref):
    out = []
    for lo, hi in BANDS:
        m = (f >= lo) & (f < hi)
        out.append(10 * np.log10(S[m].sum() + EPS) - ref)
    return out


def curve10(v, a, b):
    """series v over frames a..b resampled to 10 equally spaced points of the token (needs >= 2 frames)."""
    seg = v[a:b]
    if len(seg) < 2:
        return [np.nan] * 10
    return list(np.interp(np.linspace(0, len(seg) - 1, 10), np.arange(len(seg)), seg))


def tokens_of(seq):
    out = []
    for i, (t0, t1, ph) in enumerate(seq):
        if ph in PAUSE or ph in VOW or ph not in CLS:
            continue
        prv = seq[i - 1][2] if i > 0 else 'sil'
        nxt = seq[i + 1][2] if i + 1 < len(seq) else 'sil'
        pv, nv = prv in VOW, nxt in VOW
        pos = 'VCV' if (pv and nv) else 'CV' if nv else 'VC' if pv else 'CC'
        vow = seq[i + 1] if nv else (seq[i - 1] if pv else None)
        out.append(dict(ph=ph, pos=pos, t0=t0, t1=t1, vow=vow))
    return out


def measure_file(wavpath, lblpath, singer, cond):
    sr, x = read_wav(wavpath)
    k = label_scale(sr)
    seq = [(a * k, b * k, ph) for a, b, ph in load_labels(lblpath)]
    recs, align = measure_array(x, sr, seq, singer, cond)
    align['clock_factor'] = round(k, 6)
    return recs, align


def measure_array(x, sr, seq, singer, cond, check_align=True):
    """Measure every consonant token of audio x (mono float, rate sr) labelled by seq [(t0, t1, phone)] in audio seconds.
    The side-by-side harness calls this on our own render with the phone times the score gives, so real and synthetic
    tokens go through the same code. check_align=False for our render (its times are exact, no label clock)."""
    P = frames_power(x, sr)
    Ldb, Hdb, f, tot = frame_tracks(P, sr)
    nfr = P.shape[0]
    voiced = voiced_track(x, sr, nfr)
    align = {}
    if check_align:
        shift, corr = alignment(Ldb, seq)
        align = dict(shift_ms=round(shift * 1000), corr=round(corr, 2))
        if abs(shift) > MAX_SHIFT:          # still misaligned after the clock fix: do not measure on it
            align['excluded'] = True
            return [], align
    toks = tokens_of(seq)
    recs = []
    for t in toks:
        a, b = idx_range(t['t0'], t['t1'], nfr)
        if b - a < 2 or t['vow'] is None:
            continue
        va, vb = idx_range(t['vow'][0] + 0.25 * (t['vow'][1] - t['vow'][0]), t['vow'][0] + 0.75 * (t['vow'][1] - t['vow'][0]), nfr)
        if vb - va < 1:
            continue
        Sv = P[va:vb].mean(0)
        ref = 10 * np.log10(Sv.sum() + EPS)
        if t['ph'] in STOPS:
            sa, sb = a, b
        else:
            d = b - a
            sa, sb = a + d // 4, max(a + d // 4 + 1, b - d // 4)
        S = P[sa:sb].mean(0)
        c, sd, sk, ku = moments(S, f)
        rise = np.nan
        if b - a >= 1:
            h = Hdb
            rise = max(h[i] - h[max(0, i - 3)] for i in range(a, b))
        hfseg = Hdb[a:b]
        k = int(np.argmax(hfseg))
        rec = dict(
            singer=singer, cond=cond, ph=t['ph'], pos=t['pos'],
            dur=t['t1'] - t['t0'],
            lev=10 * np.log10(tot[a:b].mean() + EPS) - ref,
            min=float(Ldb[a:b].min() - ref),
            hf=10 * np.log10(P[sa:sb][:, f >= 2000].sum(1).mean() + EPS) - ref,
            hfpeak=float(hfseg.max() - ref), hfpeakpos=k / max(1, (b - a - 1)),
            rise=float(rise), voiced=float(voiced[a:b].mean()),
            centroid=c, sd=sd, skew=sk, kurt=ku,
            peak=peak(S, f, 100, 11000), peak_hf=peak(S, f, 2000, 11000),
            bands=band_db(S, f, ref), env=[v - ref for v in curve10(Ldb, a, b)],
            envhf=[v - ref for v in curve10(Hdb, a, b)])
        sp = S[:NSP * 4].reshape(NSP, 4).mean(1)
        rec['_spec'] = 10 * np.log10(sp + EPS) - ref
        recs.append(rec)
    return recs, align


def q(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    if len(v) == 0:
        return None
    return dict(n=int(len(v)), med=round(float(np.median(v)), 3), p25=round(float(np.percentile(v, 25)), 3),
                p75=round(float(np.percentile(v, 75)), 3))


SCALARS = ['dur', 'lev', 'min', 'hf', 'hfpeak', 'hfpeakpos', 'rise', 'voiced', 'centroid', 'sd', 'skew', 'kurt', 'peak',
           'peak_hf']


def summarise(recs):
    R = {}
    keys = sorted({(r['ph'], r['cond']) for r in recs})
    for ph, cond in keys:
        for pos in ('all', 'CV', 'VC', 'VCV'):
            sel = [r for r in recs if r['ph'] == ph and r['cond'] == cond and (pos == 'all' or r['pos'] == pos)]
            if len(sel) < 8:
                continue
            e = {k: q([r[k] for r in sel]) for k in SCALARS}
            e['bands'] = [q([r['bands'][i] for r in sel]) for i in range(len(BANDS))]
            e['env_med'] = [round(float(np.nanmedian([r['env'][i] for r in sel])), 2) if any(np.isfinite(r['env'][i]) for r in sel) else None for i in range(10)]
            e['envhf_med'] = [round(float(np.nanmedian([r['envhf'][i] for r in sel])), 2) if any(np.isfinite(r['envhf'][i]) for r in sel) else None for i in range(10)]
            R['%s|%s|%s' % (ph, pos, cond)] = e
    return R


def main():
    quick = int(sys.argv[sys.argv.index('--quick') + 1]) if '--quick' in sys.argv else 0
    wavs = sorted(glob.glob(os.path.join(WAV, '*.wav')))
    if quick:
        wavs = wavs[:quick]
    groups = {'male': MALE, 'female': FEMALE}
    recs = {'male': [], 'female': []}
    aligns = {}
    for i, w in enumerate(wavs):
        base = os.path.basename(w)[:-4]
        singer, cond, _ = base.split('_')
        lbl = os.path.join(NUS, base + '.txt')
        if not os.path.exists(lbl):
            continue
        g = 'male' if singer in MALE else 'female' if singer in FEMALE else None
        if g is None:
            continue
        r, al = measure_file(w, lbl, singer, 'sung' if cond == 'sing' else 'read')
        recs[g] += r
        aligns[base] = al
        print('[%d/%d] %s: %d consonant tokens, residual shift %+d ms (corr %.2f)%s' % (
            i + 1, len(wavs), base, len(r), al['shift_ms'], al['corr'], '  EXCLUDED' if al.get('excluded') else ''),
            flush=True)

    res = {'source': 'NUS-48E (Duan et al. 2013), Zenodo 19595152: hand phone labels + wavs', 'fit': 'male',
           'held_out': 'female', 'conventions': __doc__.split('Measurement conventions')[1].strip(),
           'n_tokens': {g: len(recs[g]) for g in recs}, 'alignment': aligns}
    for g in recs:
        res[g] = summarise(recs[g])
    # held-out check: male median inside the female inter-quartile range, per measure
    chk = {}
    for key, ev in res['male'].items():
        if key not in res['female']:
            continue
        for k in ('dur', 'lev', 'hf', 'centroid', 'peak_hf', 'voiced', 'min'):
            m, fe = ev[k], res['female'][key][k]
            if m and fe:
                chk['%s|%s' % (key, k)] = dict(male_med=m['med'], female_med=fe['med'], female_iqr=[fe['p25'], fe['p75']],
                                               inside=bool(fe['p25'] <= m['med'] <= fe['p75']))
    res['held_out_check'] = chk
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, 'w'), indent=1)

    # mean spectra (dB re vowel) per group / phone / condition for the side-by-side harness
    sp = {}
    for g in recs:
        for ph in PHONES:
            for cond in ('sung', 'read'):
                sel = [r['_spec'] for r in recs[g] if r['ph'] == ph and r['cond'] == cond]
                if len(sel) >= 8:
                    sp['%s|%s|%s' % (g, ph, cond)] = np.mean(sel, 0)
                    sp['%s|%s|%s|n' % (g, ph, cond)] = np.array(len(sel))
    np.savez(NPZ, **sp)

    print('\ntokens: male %d, female %d' % (len(recs['male']), len(recs['female'])))
    print('%-4s %-6s %4s %6s %7s %7s %7s %7s %6s %7s | %s' % (
        'ph', 'cond', 'n', 'dur', 'lev', 'min', 'hf', 'cent', 'voic', 'pk_hf', 'female med: dur lev hf cent'))
    for ph in PHONES:
        for cond in ('sung', 'read'):
            key = '%s|all|%s' % (ph, cond)
            m = res['male'].get(key)
            if not m:
                continue
            fe = res['female'].get(key)
            ftxt = ('%.3f %6.1f %6.1f %6.0f' % (fe['dur']['med'], fe['lev']['med'], fe['hf']['med'], fe['centroid']['med'])) if fe else '-'
            print('%-4s %-6s %4d %6.3f %7.1f %7.1f %7.1f %7.0f %6.2f %7.0f | %s' % (
                ph, cond, m['dur']['n'], m['dur']['med'], m['lev']['med'], m['min']['med'], m['hf']['med'],
                m['centroid']['med'], m['voiced']['med'], m['peak_hf']['med'], ftxt))
    n_in = sum(c['inside'] for c in chk.values())
    print('held-out: %d / %d male medians inside the female IQR' % (n_in, len(chk)))


if __name__ == '__main__':
    main()
