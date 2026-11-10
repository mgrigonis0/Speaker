import sys, os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice_engine import render_voice, SR

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)

BPM = 84.0
BEAT = 60.0 / BPM
INTRO = 4                      # beats of intro before the vocal
TOTAL_BEATS = 30
N = int((TOTAL_BEATS * BEAT + 3.5) * SR)
rng = np.random.default_rng(5)


def b2t(b):                    # vocal beat -> seconds
    return (INTRO + b) * BEAT


def abs_t(b):                  # absolute beat -> seconds
    return b * BEAT


# ------------------------------------------------------------ melody (C minor, baritone)
# (vocal beat, length in beats, MIDI)
notes = [
    (0.5, .5, 55), (1.0, .5, 55), (1.5, 1.0, 58), (2.5, 3.5, 60),            # what a good day
    (8.5, .5, 56), (9.0, .5, 55), (9.5, 1.5, 60), (11.0, 2.0, 63),           # what a nice time
    (13.0, .5, 62), (13.5, 1.5, 60), (15.0, .5, 58),                         # to smoke a
    (15.5, 1.0, 62), (16.5, 1.5, 58), (18.0, 1.5, 59), (19.5, .5, 62),       # rol- ley...
    (20.0, 3.5, 60),
]
# (text, onset, vowel, coda, note indices, gain dB)
syllables = [
    ('what', ['W'], 'AH', ['FLAP'], [0], 0),
    ('a', [], 'AX', [], [1], -4),
    ('good', ['G'], 'UH', [], [2], 1),
    ('day', ['D'], 'EY', [], [3], 1),
    ('what', ['W'], 'AH', ['FLAP'], [4], 0),
    ('a', [], 'AX', [], [5], -4),
    ('nice', ['N'], 'AY', ['S'], [6], 1),
    ('time', ['T'], 'AY', ['M'], [7], 1.5),
    ('to', ['T2'], 'UW', [], [8], -2),
    ('smoke', ['S', 'M'], 'OW', ['K'], [9], 1),
    ('a', [], 'AX', [], [10], -4),
    ('rol', ['R'], 'OW', [], [11], 1),
    ('ley', ['L'], 'IY', [], [12, 13, 14, 15], 0),
]


def seg_rms(x, segs, kind_pred):
    vals = []
    for s in segs:
        if kind_pred(s):
            a, b = int(s['t0'] * SR), int(s['t1'] * SR)
            if b > a:
                vals.append(x[a:b])
    return np.sqrt(np.mean(np.concatenate(vals) ** 2)) if vals else 0.0


# pass 1: calibrate frication and aspiration levels relative to vowels
mix, v, fr, segs, tr, f0 = render_voice(syllables, notes, b2t, N)
vow = seg_rms(v, segs, lambda s: s['kind'] == 'V')
fri = seg_rms(fr, segs, lambda s: s['AF'] > 0.45 and s['FF'] > 5000)       # /s/
asp = seg_rms(v, segs, lambda s: s['AH'] > 0.25)                              # aspiration
fric_gain = vow * 10 ** (-11 / 20) / fri
ah_scale = vow * 10 ** (-17 / 20) / asp
print(f'calib: vowel {vow:.4f}  fric {fri:.4f} -> gain {fric_gain:.2f}  asp {asp:.4f} -> scale {ah_scale:.2f}')

voice, v, fr, segs, tr, f0 = render_voice(syllables, notes, b2t, N, ah_scale=ah_scale,
                                          fric_gain=fric_gain)
voice = sosfilt(butter(2, 70, 'high', fs=SR, output='sos'), voice)
# gentle presence lift around 3 kHz (RBJ peaking EQ, +3 dB, Q 0.9)
from scipy.signal import lfilter
_A = 10 ** (3 / 40); _w = 2 * np.pi * 3000 / SR; _al = np.sin(_w) / (2 * 0.9)
_b = [1 + _al * _A, -2 * np.cos(_w), 1 - _al * _A]; _a = [1 + _al / _A, -2 * np.cos(_w), 1 - _al / _A]
voice = lfilter(_b, _a, voice)
voice /= np.max(np.abs(voice)) + 1e-9


# ------------------------------------------------------------ backing
def env_ar(n_s, att, rel_start, rel):
    t = np.arange(n_s) / SR
    e = np.minimum(1.0, t / max(att, 1e-4))
    e *= np.where(t < rel_start, 1.0, np.exp(-(t - rel_start) / rel))
    return e


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def place(buf, sig, t0, gain=1.0):
    a = int(t0 * SR)
    b = min(len(buf), a + len(sig))
    if b > a:
        buf[a:b] += gain * sig[:b - a]


def ep_note(m, dur, vel):
    f = mtof(m)
    L = dur + 1.5
    t = np.arange(int(L * SR)) / SR
    det = 1.0015
    tone = (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * det * t)
            + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.5)
            + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.25)
            + 0.10 * np.sin(2 * np.pi * 7.02 * f * t) * np.exp(-t / 0.03))
    e = env_ar(len(t), 0.004, dur, 0.18) * np.exp(-t / 2.2)
    trem = 1 + 0.07 * np.sin(2 * np.pi * 4.6 * t)
    return vel * tone * e * trem


def bass_note(m, dur, vel):
    f = mtof(m)
    t = np.arange(int((dur + 0.4) * SR)) / SR
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    x = np.tanh(1.6 * x) / np.tanh(1.6)
    return vel * x * env_ar(len(t), 0.008, dur, 0.07) * (0.55 + 0.45 * np.exp(-t / 0.5))


def pad_chord(ms, dur):
    t = np.arange(int((dur + 0.8) * SR)) / SR
    x = np.zeros_like(t)
    for m in ms:
        for dt in (-0.004, 0.004):
            f = mtof(m) * (1 + dt)
            for h in range(1, 12):
                x += np.sin(2 * np.pi * f * h * t + h) / h
    e = env_ar(len(t), 0.5, dur, 0.4)
    return x * e


def kick():
    t = np.arange(int(0.45 * SR)) / SR
    f = 46 + 85 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.28) + 0.3 * np.exp(-t / 0.003) * rng.standard_normal(len(t))


def snare():
    t = np.arange(int(0.35 * SR)) / SR
    nz = sosfilt(butter(2, [1200, 6500], 'band', fs=SR, output='sos'), rng.standard_normal(len(t)))
    return 0.8 * nz * np.exp(-t / 0.11) + 0.5 * np.sin(2 * np.pi * 185 * t) * np.exp(-t / 0.07)


def hat(open_=False):
    t = np.arange(int(0.3 * SR)) / SR
    nz = sosfilt(butter(2, 7000, 'high', fs=SR, output='sos'), rng.standard_normal(len(t)))
    return nz * np.exp(-t / (0.14 if open_ else 0.028))


# chord map in absolute beats: (start, length, ep voicing, pad voicing, bass line [(off,dur,midi)])
CM = [51, 55, 58, 62]
chords = [
    (0, 4, CM, [48, 55, 63], [(0, 1.5, 36), (1.5, .5, 36), (2.5, 1, 43), (3.5, .5, 48)]),
    (4, 4, CM, [48, 55, 63], [(0, 1.25, 36), (1.5, 1, 36), (2.75, .75, 43), (3.5, .5, 46)]),
    (8, 4, [56, 60, 63, 67], [44, 51, 60], [(0, 1.5, 32), (1.75, .75, 32), (2.5, 1.5, 39)]),
    (12, 4, [53, 56, 60, 63], [41, 48, 56], [(0, 1, 41), (1.5, .5, 41), (2, 1, 48), (3, 1, 44)]),
    (16, 4, [51, 55, 58, 63], [39, 46, 55], [(0, 1.5, 39), (1.5, 1, 39), (2.75, 1.25, 46)]),
    (20, 2, [53, 58, 62, 65], [38, 46, 53], [(0, 1, 38), (1, 1, 41)]),
    (22, 2, [53, 59, 62, 67], [43, 50, 59], [(0, 1, 31), (1, 1, 35)]),
    (24, 6, [51, 55, 60, 62, 67], [36, 48, 55, 63], [(0, 5.5, 36)]),
]
comp = {
    0: [(0, 1.5, .8), (1.5, 1, .55), (2.5, 1.5, .7)],
    4: [(0, 0.75, .8), (0.75, 1.25, .55), (2, 1, .7), (3.5, .5, .5)],
    8: [(0.5, 1, .7), (1.5, 1, .55), (3, 1, .65)],
    12: [(0, 1.5, .8), (1.75, .75, .5), (2.5, 1.5, .7)],
    16: [(0, 0.75, .75), (0.75, 1.25, .5), (2, 1.5, .7), (3.5, .5, .45)],
    20: [(0, 1, .75), (1, 1, .55)],
    22: [(0, 1.5, .75), (1.5, .5, .5)],
    24: [(0, 5.5, .8)],
}
ep = np.zeros((N, 2)); bass = np.zeros(N); pad = np.zeros(N); drums = np.zeros((N, 2))
for (st, ln, voic, padv, bl) in chords:
    for (off, d, vel) in comp[st]:
        for k, m in enumerate(voic):
            sig = ep_note(m, d * BEAT, vel * (0.9 + 0.2 * rng.random()))
            strum = 0.012 * k
            pan = 0.35 + 0.3 * (k / max(1, len(voic) - 1))
            place(ep[:, 0], sig, abs_t(st + off) + strum, 1 - pan)
            place(ep[:, 1], sig, abs_t(st + off) + strum, pan)
    place(pad, pad_chord(padv, ln * BEAT), abs_t(st))
    for (off, d, m) in bl:
        place(bass, bass_note(m, d * BEAT * 0.95, 1.0), abs_t(st + off))
pad = sosfilt(butter(2, 1400, 'low', fs=SR, output='sos'), pad)

kick_pat = {0: [0, 2.5], 1: [0, 1.75, 2.5], 2: [0, 2.5, 3.25], 3: [0, 0.75, 2.5],
            4: [0, 1.75, 2.5], 5: [0, 2.5, 3.5], 6: [0]}
K, S = kick(), snare()
for bar in range(7):
    b0 = bar * 4
    for kb in kick_pat[bar]:
        place(drums[:, 0], K, abs_t(b0 + kb), 0.9); place(drums[:, 1], K, abs_t(b0 + kb), 0.9)
    if bar >= 1 and bar < 6:
        for sb in (1, 3):
            place(drums[:, 0], S, abs_t(b0 + sb), 0.55); place(drums[:, 1], S, abs_t(b0 + sb), 0.6)
        if bar in (2, 4):
            place(drums[:, 1], S, abs_t(b0 + 3.75), 0.15)
    if bar < 6:
        for e8 in range(8):
            off = e8 * 0.5 + (0.06 if e8 % 2 else 0.0)
            vel = (0.45 if e8 % 2 == 0 else 0.28) * (0.85 + 0.3 * rng.random())
            h = hat(open_=(e8 == 7 and bar in (1, 3)))
            place(drums[:, 1], h, abs_t(b0 + off), vel); place(drums[:, 0], h, abs_t(b0 + off), vel * 0.5)
# soft crash on the final chord
tcr = np.arange(int(2.5 * SR)) / SR
crash = sosfilt(butter(2, 3000, 'high', fs=SR, output='sos'), rng.standard_normal(len(tcr))) * np.exp(-tcr / 0.8)
place(drums[:, 0], crash, abs_t(24), 0.18); place(drums[:, 1], crash, abs_t(24), 0.2)
drums = sosfilt(butter(2, 9000, 'low', fs=SR, output='sos'), drums, axis=0)


# ------------------------------------------------------------ reverb + mix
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


def norm_to(x, target_db):
    return x * (10 ** (target_db / 20) / rms(x))


vox = norm_to(voice, -16)
vox_st = np.stack([vox, vox], 1)
mix = (vox_st + 0.22 * verb(vox)
       + norm_to(ep, -27) + 0.25 * verb(norm_to(ep, -27))
       + np.stack([norm_to(pad, -33)] * 2, 1)
       + np.stack([norm_to(bass, -24)] * 2, 1)
       + norm_to(drums, -27))
mix = np.tanh(1.2 * mix / np.max(np.abs(mix))) / np.tanh(1.2)
mix *= 0.89

dry = vox / np.max(np.abs(vox)) * 0.89
wet = vox_st + 0.22 * verb(vox)
wet = wet / np.max(np.abs(wet)) * 0.89


def save(name, x):
    p = os.path.join(OUT, name + '.wav')
    wavfile.write(p, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-b:a', '192k',
                    os.path.join(OUT, name + '.mp3')], check=True)


save('rolley_full_mix', mix)
save('rolley_vocal_only', wet)
np.save(os.path.join(OUT, 'f0.npy'), f0[::100])
np.save(os.path.join(OUT, 'dry.npy'), dry.astype(np.float32))
print('done', len(mix) / SR, 's')
