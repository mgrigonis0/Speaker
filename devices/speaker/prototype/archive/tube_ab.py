"""Step A render: 'what a good day' through the throat tube (baritone + woman), calibrated with
Praat, measured, and assembled as an A/B against the v2 formant engine (out/dry_*.npy from song2.py)."""
import os, sys, subprocess, copy
import numpy as np
import parselmouth
from parselmouth.praat import call
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, lfilter, welch

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import voice_engine2 as ve2
from voice_engine import CONS, resolve_formants
from tube_engine import (SR, n_sections, fit_shape, constrict, synth_tube, DX)

OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
BEAT = 60 / 84.0
def b2t(b): return (4 + b) * BEAT

notes = [(0.5, .5, 55), (1.0, .5, 55), (1.5, 1.0, 58), (2.5, 3.5, 60)]
syllables = [('what', ['W'], 'AH', ['FLAP'], [0], 0), ('a', [], 'AX', [], [1], -4),
             ('good', ['G'], 'UH', [], [2], 1), ('day', ['D'], 'EY', [], [3], 1)]
N_SAMPLES = int((b2t(6.0) + 2.0) * SR)
HOP = 32

VOICES = {
    'baritone': dict(length=16.9, epi=1.2, rd=1.0, hnr=23.0),
    'woman': dict(length=14.1, epi=0.9, rd=1.4, hnr=20.0),
}
# consonants: (place, closure area cm^2) for closure / burst sub-segments
STOPS = {'G': 'velar', 'D': 'alveolar', 'T': 'alveolar', 'T2': 'alveolar', 'K': 'velar'}

# tag every consonant sub-segment with its phoneme name and index
CONS_T = {name: [dict(s, ph=name, sub=j) for j, s in enumerate(subs)] for name, subs in CONS.items()}


def build(voice):
    V = VOICES[voice]; P = ve2.PRESETS[voice]
    n = n_sections(V['length'])
    ve2.CONS = CONS_T
    segs, pstarts, pends = ve2.build_segments2(syllables, notes, b2t, P['cscale'], seed=1)
    segs = resolve_formants(segs)
    tr = ve2.tracks2(copy.deepcopy(segs), N_SAMPLES, P)
    f0, amp_trem = ve2.f0_track2(notes, syllables, b2t, N_SAMPLES, P, pstarts)
    fs = np.array(P['fscale'])
    xs, shapes, npos = [], [], np.zeros(N_SAMPLES)
    for s in segs:
        if s['kind'] == 'C' and s.get('ph') in STOPS:
            from voice_engine import VOWELS
            base = fit_shape(np.array(VOWELS[s['vowel_ref']]['F']) * fs, n, V['epi'])[0]
            A, p = constrict(base, STOPS[s['ph']], 0.001 if s['sub'] == 0 else 0.08)
            if s['sub'] > 0:
                npos[int(s['t0'] * SR):int(s['t1'] * SR) + 1] = p + 1
        elif s['kind'] == 'C' and s.get('ph') == 'FLAP':
            base = fit_shape(np.array(s['F']) * fs, n, V['epi'])[0]
            A, p = constrict(base, 'alveolar', 0.25)
        else:
            A = fit_shape(np.array(s['F']) * fs, n, V['epi'])[0]
        dur = s['t1'] - s['t0']
        tt = min(0.03 if s['kind'] != 'C' else 0.006, dur / 2.2)
        xs += [s['t0'] + tt, s['t1'] - tt]; shapes += [A, A]
    xs = np.array(xs); shapes = np.array(shapes)
    tf = (np.arange(N_SAMPLES // HOP + 1) * HOP) / SR
    idx = np.clip(np.searchsorted(xs, tf) - 1, 0, len(xs) - 2)
    w = np.clip((tf - xs[idx]) / np.maximum(xs[idx + 1] - xs[idx], 1e-9), 0, 1)[:, None]
    areas = shapes[idx] * (1 - w) + shapes[idx + 1] * w
    areas = np.exp(uniform_filter_t(np.log(areas), 6))
    rd = V['rd'] + (tr['OQ'] - P['oq']) * 2.5
    tend = b2t(notes[-1][0] + notes[-1][1]); t = np.arange(N_SAMPLES) / SR
    fade = np.clip((tend - t) / 1.4, 0, 1) ** 1.3; fade[t < tend - 1.4] = 1.0
    AV = tr['AV'] * (1 + amp_trem) * fade
    return dict(areas=areas, f0=f0, AV=AV, AH=tr['AH'], AF=tr['AF'], NPOS=npos, RD=rd, segs=segs, n=n)


def uniform_filter_t(x, size):
    from scipy.ndimage import uniform_filter1d
    return uniform_filter1d(x, size, axis=0)


def render(b, ah_k, af_k, br_k=1.0, seed=7):
    m = np.clip(b['AV'] / 0.6, 0, 1)
    breath = (m < 0.05) & (b['AH'] > 0.06)             # breath intakes / releases
    AH = b['AH'] * 0.02 * (1 + (ah_k - 1) * m) * np.where(breath, br_k, 1.0)   # 0.02 = source scaling
    y = synth_tube(b['areas'], HOP, b['f0'], b['AV'], AH, b['AF'] * af_k, b['NPOS'], b['RD'],
                   0.002, 0.015, 0.02, seed)
    return sosfilt(butter(2, 70, 'high', fs=SR, output='sos'), y)


def vowel_spans(segs, pad=0.03):
    return [(s['t0'] + pad, s['t1'] - pad) for s in segs if s['kind'] == 'V' and s['t1'] - s['t0'] > 0.12]


def praat_measures(y, segs, fmin, fmax):
    parts = [y[int(a * SR):int(b * SR)] for a, b in vowel_spans(segs)]
    x = np.concatenate(parts); x = x / np.max(np.abs(x))
    snd = parselmouth.Sound(x, SR)
    pp = call(snd, 'To PointProcess (periodic, cc)', fmin, fmax)
    jit = call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3) * 100
    shim = call([snd, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100
    h = snd.to_harmonicity_cc(0.01, fmin, 0.1, 1.0).values
    return jit, shim, float(np.mean(h[h > -100]))


def seg_rms(y, segs, pred):
    v = [y[int(s['t0'] * SR):int(s['t1'] * SR)] for s in segs if pred(s)]
    v = [a for a in v if len(a)]
    return np.sqrt(np.mean(np.concatenate(v) ** 2)) if v else 1e-9


def make(voice):
    b = build(voice); V = VOICES[voice]
    fmin, fmax = (75, 500) if voice == 'baritone' else (150, 900)
    af_k, ah_k = 1.0, 1.0
    # bursts at -18 dB re vowel (same rule as song2)
    y = render(b, ah_k, af_k)
    vow = seg_rms(y, b['segs'], lambda s: s['kind'] == 'V')
    bur = seg_rms(y, b['segs'], lambda s: s.get('AF', 0) > 0)
    af_k = af_k * vow * 10 ** (-18 / 20) / max(bur, 1e-9) if bur > 0 else 1.0
    # breath intake at -28 dB re vowel (soft, audible)
    br = seg_rms(y, b['segs'], lambda s: s['kind'] == 'SIL' and s['AH'] > 0.08)
    br_k = vow * 10 ** (-28 / 20) / max(br, 1e-9)
    for it in range(5):
        y = render(b, ah_k, af_k, br_k)
        jit, shim, hnr = praat_measures(y, b['segs'], fmin, fmax)
        print(f'  {voice}: aspiration x{ah_k:.2f} -> Praat HNR {hnr:.1f} dB, jitter {jit:.2f}%, shimmer {shim:.2f}%')
        if abs(hnr - V['hnr']) < 0.7:
            break
        ah_k = float(np.clip(ah_k * 10 ** ((hnr - V['hnr']) / 20), 0.02, 50))
    return y / np.max(np.abs(y)), b


def peq(x, f, db, q):
    A = 10 ** (db / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q)
    return lfilter([1 + al * A, -2 * np.cos(w), 1 - al * A], [1 + al / A, -2 * np.cos(w), 1 - al / A], x)


rng = np.random.default_rng(9)
t_ir = np.arange(int(1.7 * SR)) / SR
IR = rng.standard_normal((len(t_ir), 2)) * np.exp(-t_ir / (1.7 / 6.9))[:, None]
IR = sosfilt(butter(1, 5500, 'low', fs=SR, output='sos'), IR, axis=0); IR[:int(0.02 * SR)] = 0
IR /= np.sqrt(np.sum(IR ** 2, axis=0))


def wet(x):
    x = x / np.sqrt(np.mean(x ** 2))
    s = np.stack([x, x], 1) + 0.2 * np.stack([fftconvolve(x, IR[:, c])[:len(x)] for c in range(2)], 1)
    return s / np.max(np.abs(s)) * 0.89


def ltas(x):
    f, Pw = welch(x, SR, nperseg=4096)
    e = [63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]
    b = np.array([10 * np.log10(Pw[(f >= a) & (f < c)].sum() + 1e-20) for a, c in zip(e[:-1], e[1:])])
    return np.round(b - b.max())


if __name__ == '__main__':
    st, en = int(b2t(-1.0) * SR), int((b2t(6.0) + 1.2) * SR)
    gap = np.zeros((int(0.8 * SR), 2))
    parts = []
    for voice in ('baritone', 'woman'):
        y, b = make(voice)
        y = peq(y, 3000, 3.0, 0.9)
        np.save(os.path.join(OUT, f'tube_{voice}.npy'), y.astype(np.float32))
        old = np.load(os.path.join(OUT, f'dry_{voice}.npy')).astype(float)
        parts += [wet(old)[st:en], gap, wet(y)[st:en], gap]
        # formant accuracy at vowel midpoints (Praat Burg) vs targets
        snd = parselmouth.Sound(y, SR)
        fm = snd.to_formant_burg(0.005, 5, 5000 if voice == 'baritone' else 5500)
        fsc = np.array(ve2.PRESETS[voice]['fscale'])
        rows = []
        for s in b['segs']:
            if s['kind'] == 'V' and s['t1'] - s['t0'] > 0.12:
                tm = 0.5 * (s['t0'] + s['t1'])
                got = [fm.get_value_at_time(i, tm) for i in (1, 2, 3)]
                rows.append((np.round(np.array(s['F']) * fsc), np.round(got)))
        print(f'  {voice} formants target -> measured:', [(list(a), list(g)) for a, g in rows])
        print(f'  {voice} LTAS tube {list(ltas(y))}  v2 {list(ltas(old))}')
    ab = np.concatenate(parts)
    p = os.path.join(OUT, 'tube_ab_good_day.wav')
    wavfile.write(p, SR, (np.clip(ab, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-b:a', '192k', p[:-4] + '.mp3'], check=True)
    print('wrote', p[:-4] + '.mp3')
