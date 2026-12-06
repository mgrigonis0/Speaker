"""d103: timbre in detail (the user 20:57: "5 bands is very averaged, not precise ... see very in depth how the timbres
are constructed"). Per voice, from voiced singing (frames classed as d102b, 10 ms hop, 2048-point FFT):
  - the spectral envelope of each situation at 1/12 octave, 80 Hz - 10 kHz (each frame normalised to its own 100 Hz -
    10 kHz energy, so shape not loudness);
  - the harmonic envelope of held vowels: each harmonic's level (peak within +-3 % of k x f0) re the frame's total, binned
    by its frequency at 1/6 octave (the voice's own partials, not the noise between them), and the noise floor between
    harmonics (minimum between partials) the same way: harmonics-to-noise by frequency;
  - transitions in time: 1/6-octave spectra every 10 ms from 100 ms before to 200 ms after each voicing onset (consonant
    -> vowel) and from 200 ms before to 100 ms after each voicing offset (vowel -> consonant), each frame normalised to
    the mean of the held vowel after (onset) / before (offset), so the maps show level and shape relative to the vowel.
Real: LM-SSD 4F, 1M, 2M (close mic, no bleed; 8 takes each), AlbumDB lead (10). Ours: the 16 suite lines at the real
singers' median pitch (man 192 Hz, woman 242 Hz), today's defaults.
    python3 -I d103_fine.py real | ours     -> fine_real.npz / fine_ours.npz"""
import os, sys, glob, json
import numpy as np, parselmouth
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
N = 2048
F12 = 80 * 2 ** (np.arange(0, np.log2(10000 / 80) * 12 + 1) / 12)        # 1/12-octave centres
F6 = 80 * 2 ** (np.arange(0, np.log2(10000 / 80) * 6 + 1) / 6)
TON = np.arange(-10, 21); TOFF = np.arange(-20, 11)


def band(P, fr, cents, w):
    """energy in each fractional-octave band from the mean power density of the FFT bins inside it (the nearest bin's
    where a low band is narrower than a bin), times the band's width in bins"""
    df = fr[1] - fr[0]; out = []
    for c in cents:
        lo, hi = c * 2 ** (-w / 2), c * 2 ** (w / 2); m = (fr >= lo) & (fr < hi)
        dens = P[..., m].mean(-1) if m.any() else P[..., int(np.argmin(np.abs(fr - c)))]
        out.append(dens * (hi - lo) / df)
    return np.array(out).T


def analyse(y, sr, acc):
    y = np.asarray(y, float); y = y if y.ndim == 1 else y.mean(1); y = y / (np.abs(y).max() + 1e-12)
    p = parselmouth.Sound(y, float(sr)).to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=1000)
    f0 = p.selected_array['frequency']; tp = p.xs(); w = np.hanning(N); fr = np.fft.rfftfreq(N, 1 / sr)
    X = np.zeros((len(tp), len(fr))); ok = np.zeros(len(tp), bool)
    for j, t in enumerate(tp):
        i = int(t * sr) - N // 2
        if 0 <= i and i + N <= len(y): X[j] = np.abs(np.fft.rfft(y[i:i + N] * w)) ** 2; ok[j] = True
    tot = X[:, (fr >= 100) & (fr < 10000)].sum(1) + 1e-20; E = 10 * np.log10(tot); v = (f0 > 0) & ok
    gmax = E[ok].max(); lm = np.array([E[max(0, i - 15):i + 16].max() for i in range(len(E))])
    flux = np.r_[0, np.mean(np.abs(np.diff(10 * np.log10(X[:, (fr > 200) & (fr < 5000)] + 1e-20), axis=0)), 1)]
    fl50 = np.percentile(flux[v], 50) if v.any() else 0
    hold = v & (E > lm - 8) & (flux < fl50) & (E > gmax - 40)
    S = band(X / tot[:, None], fr, F12, 1 / 12)
    acc.setdefault('hold12', []).extend(list(S[hold]))
    lowv = v & (E < lm - 10) & (E > lm - 30); acc.setdefault('low12', []).extend(list(S[lowv]))
    noi = (~v) & ok & (E > gmax - 40) & (X[:, (fr >= 4000) & (fr < 8000)].sum(1) > 0.25 * tot); acc.setdefault('noise12', []).extend(list(S[noi]))
    for j in np.where(hold)[0][::3]:          # harmonics and the noise between them
        h = []; nz = []
        for k in range(1, 200):
            fk = k * f0[j]
            if fk > 10000: break
            m = (fr >= fk * 0.97) & (fr <= fk * 1.03); m2 = (fr >= (k + 0.35) * f0[j]) & (fr <= (k + 0.65) * f0[j])
            if m.any(): h.append((fk, X[j, m].max() / tot[j]))
            if m2.any(): nz.append(((k + 0.5) * f0[j], X[j, m2].min() / tot[j]))
        for fk, a in h:
            b = int(np.argmin(np.abs(np.log2(F6 / fk)))); acc.setdefault('harm', []).append((b, 10 * np.log10(a + 1e-20)))
        for fk, a in nz:
            b = int(np.argmin(np.abs(np.log2(F6 / fk)))); acc.setdefault('nz', []).append((b, 10 * np.log10(a + 1e-20)))
    S6 = band(X, fr, F6, 1 / 6)
    for j in range(len(tp)):                  # onsets / offsets
        if v[j] and j >= 4 and not v[j - 4:j].any() and j + 20 < len(tp) and E[j] > gmax - 40:
            after = hold[j + 5:j + 25]
            if after.any():
                ref = S6[j + 5:j + 25][after].mean(0); acc.setdefault('on', []).append(10 * np.log10(S6[j + TON] / ref + 1e-20))
        if v[j] and j + 4 < len(tp) and not v[j + 1:j + 5].any() and j - 20 >= 0 and j + 10 < len(tp) and E[j] > gmax - 40:
            before = hold[j - 25:j - 5]
            if before.any():
                ref = S6[j - 25:j - 5][before].mean(0); acc.setdefault('off', []).append(10 * np.log10(S6[j + TOFF] / ref + 1e-20))


def finish(acc):
    out = {}
    for k in ('hold12', 'low12', 'noise12'):
        out[k] = 10 * np.log10(np.mean(acc[k], 0) + 1e-20) if acc.get(k) else np.full(len(F12), np.nan)
    for k in ('harm', 'nz'):
        a = np.array(acc[k]); out[k] = np.array([np.median(a[a[:, 0] == b, 1]) if (a[:, 0] == b).sum() > 20 else np.nan for b in range(len(F6))])
    for k in ('on', 'off'):
        out[k] = np.median(np.array(acc[k]), 0) if acc.get(k) else None; out['n_' + k] = len(acc.get(k, []))
    out['n_hold'] = len(acc.get('hold12', []))
    return out


if __name__ == '__main__':
    res = {}
    if sys.argv[1] == 'real':
        A = '/home/claude/data/lmssd/LM-SSD/audio/'
        for name, pat in (('woman_4F', A + '*_CM_C0_4F_*.wav'), ('man_1M', A + '*_CM_C0_1M_*.wav'), ('man_2M', A + '*_CM_C0_2M_*.wav'), ('man_album', '/home/claude/data/albumdb/stems_raw/*/vox_lead.wav')):
            acc = {}
            for f in sorted(glob.glob(pat))[:10]:
                sr, y = wavfile.read(f); analyse(y, sr, acc)
            res[name] = finish(acc); print(name, 'hold frames', res[name]['n_hold'], 'onsets', res[name]['n_on'], 'offsets', res[name]['n_off'], flush=True)
    else:
        PROTO = os.path.join(HERE, '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO); os.chdir(PROTO)
        import line_probe as LP, asr_suite as AS
        lines = [(n, *(AS.SUITE.get(n) or AS._S2[n])) for n in ['n%d' % i for i in range(8)] + ['m%d' % i for i in range(8)]]
        for who, body, ref in (('man', 'male', 192.0), ('woman', 'female', 241.9)):
            os.environ['V2_BODY'] = body
            import importlib, cfg, v2, score
            for m_ in (v2, score, LP): importlib.reload(m_)
            acc = {}
            for n, T_, N_ in lines:
                med = np.median([m for m, d in N_]); sh = round(12 * np.log2(ref / 440.0) + 69 - med)
                y, fs, art = LP.render_ours(T_, [(m + sh, d) for m, d in N_]); analyse(np.nan_to_num(np.asarray(y, float)), fs, acc)
            res[who] = finish(acc); print(who, 'hold frames', res[who]['n_hold'], 'onsets', res[who]['n_on'], 'offsets', res[who]['n_off'], flush=True)
    flat = {'F12': F12, 'F6': F6, 'TON': TON, 'TOFF': TOFF}
    for k, d in res.items():
        for kk, vv in d.items():
            if vv is not None: flat[k + '__' + kk] = np.asarray(vv)
    np.savez(os.path.join(HERE, 'fine_%s.npz' % sys.argv[1]), **flat)
