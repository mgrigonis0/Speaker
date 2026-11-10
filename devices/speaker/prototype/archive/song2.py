import sys, os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backing as bk
from voice_engine2 import render_voice2, PRESETS, SR

OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
N, BEAT, INTRO = bk.N, bk.BEAT, bk.INTRO
rng = np.random.default_rng(9)


def b2t(b):
    return (INTRO + b) * BEAT


notes_all = [
    (0.5, .5, 55), (1.0, .5, 55), (1.5, 1.0, 58), (2.5, 3.5, 60),
    (8.5, .5, 56), (9.0, .5, 55), (9.5, 1.5, 60), (11.0, 2.0, 63),
    (13.0, .5, 62), (13.5, 1.5, 60), (15.0, .5, 58),
    (15.5, 1.0, 62), (16.5, 1.5, 58), (18.0, 1.5, 59), (19.5, .5, 62),
    (20.0, 3.5, 60),
]
syllables_all = [
    ('what', ['W'], 'AH', ['FLAP'], [0], 0), ('a', [], 'AX', [], [1], -4),
    ('good', ['G'], 'UH', [], [2], 1), ('day', ['D'], 'EY', [], [3], 1),
    ('what', ['W'], 'AH', ['FLAP'], [4], 0), ('a', [], 'AX', [], [5], -4),
    ('nice', ['N'], 'AY', ['S'], [6], 1), ('time', ['T'], 'AY', ['M'], [7], 1.5),
    ('to', ['T2'], 'UW', [], [8], -2), ('smoke', ['S', 'M'], 'OW', ['K'], [9], 1),
    ('a', [], 'AX', [], [10], -4), ('rol', ['R'], 'OW', [], [11], 1),
    ('ley', ['L'], 'IY', [], [12, 13, 14, 15], 0),
]

notes = notes_all[:4]
syllables = syllables_all[:4]
CUT = int((b2t(6.0) + 1.2) * SR)   # just 'what a good day'


def seg_rms(x, segs, pred):
    vals = [x[int(s['t0'] * SR):int(s['t1'] * SR)] for s in segs if pred(s)]
    vals = [v for v in vals if len(v)]
    return np.sqrt(np.mean(np.concatenate(vals) ** 2)) if vals else 1e-9


def peq(x, f, db, q):
    A = 10 ** (db / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return lfilter(b, a, x)


# 1) calibrate stop aspiration and frication on the FULL lyric (it contains /t/, /k/, /s/),
#    exactly as in the version-1 render
v, fr, segs, tr, f0 = render_voice2(syllables_all, notes_all, b2t, N, 'baritone')
vow = seg_rms(v, segs, lambda s: s['kind'] == 'V')
asp = seg_rms(v, segs, lambda s: s['AH'] > 0.25)
fri = seg_rms(fr, segs, lambda s: s['AF'] > 0.45 and s['FF'] > 5000)
AH_SCALE = vow * 10 ** (-17 / 20) / asp
FRIC_RATIO = 10 ** (-11 / 20) / fri       # frication gain per unit of vowel RMS
print(f'calibration (full lyric): AH_SCALE {AH_SCALE:.3f}, fric gain {FRIC_RATIO * vow:.3f}')

# 2) breathiness from published voice data: harmonics-to-noise ratio of healthy adults
#    is about 21-25 dB (Banh et al.); women are measurably breathier (CPP, H1-H2) and
#    aging adds glottal leakage (bowing). Targets for the vowel portions:
HNR_TARGET = dict(baritone=23.0, bass=23.0, old_man=17.0, woman=20.0, old_woman=16.0, child=20.0)


def praat_hnr(x, f0, segs):
    """Boersma (1993)-style autocorrelation HNR, as Praat measures it: 4.5-period Hann
    windows, autocorrelation normalised by the window's own, peak near the pitch period.
    Jitter, shimmer and aspiration all count as 'noise', as in the published norms."""
    vals = []
    for s in segs:
        if s['kind'] != 'V' or s['t1'] - s['t0'] < 0.15:
            continue
        t = s['t0'] + 0.04
        while t < s['t1'] - 0.06:
            i = int(t * SR); per = SR / f0[i]
            L = int(4.5 * per)
            fr = x[i:i + L]
            if len(fr) < L:
                break
            w = np.hanning(L)
            a = np.correlate(fr * w, fr * w, 'full')[L - 1:]
            aw = np.correlate(w, w, 'full')[L - 1:]
            r = a / (a[0] * aw / aw[0] + 1e-12)
            lo, hi = int(per * 0.9), min(int(per * 1.1) + 1, L // 2)
            rm = np.clip(np.max(r[lo:hi]), 1e-6, 0.999999)
            vals.append(10 * np.log10(rm / (1 - rm)))
            t += 0.01
    return float(np.mean(vals))


def make_voice(preset):
    k = 1.0
    for it in range(5):
        v, fr, segs, tr, f0 = render_voice2(syllables, notes, b2t, N, preset,
                                            ah_scale=AH_SCALE, breath_k=k)
        h = praat_hnr(v, f0, segs)
        print(f'  {preset}: aspiration x{k:.2f} -> HNR {h:.1f} dB (target {HNR_TARGET[preset]})')
        if abs(h - HNR_TARGET[preset]) < 0.7 or (h < HNR_TARGET[preset] and k <= 0.05):
            break
        k = float(np.clip(k * 10 ** ((h - HNR_TARGET[preset]) / 20), 0.05, 20))
    vow = seg_rms(v, segs, lambda s: s['kind'] == 'V')
    fr = fr * FRIC_RATIO * vow
    # set each noise event explicitly relative to the vowel level:
    # /s/ -11 dB (as calibrated), stop bursts -18 dB (brief transients)
    g = np.ones(len(fr))
    for s in segs:
        if s['AF'] > 0 and s['FF'] < 5000:
            a, b = int(s['t0'] * SR), int(s['t1'] * SR) + int(0.004 * SR)
            lvl = np.sqrt(np.mean(fr[a:b] ** 2)) + 1e-12
            g[a:b] = vow * 10 ** (-18 / 20) / lvl
    from scipy.ndimage import uniform_filter1d
    fr = fr * uniform_filter1d(g, int(0.002 * SR))
    x = v + fr
    # report noise events vs vowel level
    rep = []
    for s in segs:
        a, b = int(s['t0'] * SR), int(s['t1'] * SR)
        if b - a < 10:
            continue
        if s['kind'] == 'SIL' and s['AH'] > 0.08:
            rep.append(('breath-in', 20 * np.log10(np.sqrt(np.mean(x[a:b] ** 2)) / vow)))
        elif s['AF'] > 0:
            rep.append(('burst', 20 * np.log10(np.sqrt(np.mean(x[a:b] ** 2)) / vow)))
    print('   noise events dB re vowel:', [(n, round(d, 1)) for n, d in rep])
    hp = 70 if PRESETS[preset]['transpose'] <= 0 else 120
    x = sosfilt(butter(2, hp, 'high', fs=SR, output='sos'), x)
    x = peq(x, 3000, 3.0, 0.9)
    if PRESETS[preset]['sf_boost'] > 0:                     # singer's formant cluster
        x = peq(x, 2600, PRESETS[preset]['sf_boost'], 1.6)
    return x / (np.max(np.abs(x)) + 1e-9), f0


def make_ir(sec=1.7):
    t = np.arange(int(sec * SR)) / SR
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t / (sec / 6.9))[:, None]
    ir = sosfilt(butter(1, 5500, 'low', fs=SR, output='sos'), ir, axis=0)
    ir[:int(0.02 * SR)] = 0
    return ir / np.sqrt(np.sum(ir ** 2, axis=0))


IR = make_ir()


def verb(x):
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    return np.stack([fftconvolve(x[:, c], IR[:, c])[:len(x)] for c in range(2)], 1)


def rms(x):
    return np.sqrt(np.mean(x ** 2)) + 1e-12


def norm_to(x, db):
    return x * (10 ** (db / 20) / rms(x))


band = (norm_to(bk.ep, -27) + 0.25 * verb(norm_to(bk.ep, -27))
        + np.stack([norm_to(bk.pad, -33)] * 2, 1) + np.stack([norm_to(bk.bass, -24)] * 2, 1)
        + norm_to(bk.drums, -27))


def mixdown(voice):
    vox = norm_to(voice, -16)
    m = np.stack([vox, vox], 1) + 0.2 * verb(vox) + band
    m = np.tanh(1.2 * m / np.max(np.abs(m))) / np.tanh(1.2)
    w = np.stack([vox, vox], 1) + 0.2 * verb(vox)
    return m * 0.89, w / np.max(np.abs(w)) * 0.89


def save(name, x):
    p = os.path.join(OUT, name + '.wav')
    wavfile.write(p, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-b:a', '192k',
                    os.path.join(OUT, name + '.mp3')], check=True)


order = ['baritone', 'bass', 'old_man', 'woman', 'old_woman', 'child']
gap = np.zeros((int(0.8 * SR), 2))
full_parts, vox_parts = [], []
for p in order:
    voice, f0 = make_voice(p)
    m, w = mixdown(voice)
    np.save(os.path.join(OUT, f'dry_{p}.npy'), voice.astype(np.float32))
    st = int(b2t(-1.0) * SR)
    full_parts += [m[st:CUT], gap]
    vox_parts += [w[st:CUT], gap]
    print(p, 'done', f'F0 range {np.percentile(f0[voice != 0], 5):.0f}-{np.percentile(f0, 95):.0f} Hz')
save('good_day_lineup_with_band', np.concatenate(full_parts))
save('good_day_lineup_vocals_only', np.concatenate(vox_parts))
