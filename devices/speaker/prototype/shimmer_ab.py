"""Step 1: slow (1/f) micro-fluctuation, rendered and measured (tube engine v3).

Variants = depth settings of four 1/f sources (all 1/f between 0.5 and 40 Hz, unit-std then scaled):
  jit    period, fraction            (v2 white per-pulse jitter stays on top)
  shim   amplitude, fraction         (common to all harmonics)
  rd     pulse shape Rd, fraction    (moves high harmonics against low ones)
  tract  log-area wander of the first 3 spatial modes of the tract (moves formants a little,
         so harmonics on either side of a resonance move in opposite directions)
Each variant is rendered for baritone and woman with the same calibration as tube_ab2.make
(bursts -18 dB, breaths -28 dB, Praat HNR to target), saved to out/tube3_<voice>_<variant>.npy and
measured with harm_analysis + perf_analysis + Praat.

Run from prototype/:  python3 shimmer_ab.py [variant ...]   ->  ../renders/shimmer_ab.json
"""
import os, sys, json, time
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tube_ab2 as T2
from tube_ab2 import build, s_smooth, VOICES, SR, HOP, N_SAMPLES, seg_rms, praat_measures, OUT
from tube_engine2 import sinus_spec
from tube_engine3 import synth_tube3
import perf_analysis as P
import harm_analysis as H

VARIANTS = {
    'v2':      dict(jit=0.0,   shim=0.0,  rd=0.0,  tract=0.0),
    'low':     dict(jit=0.002, shim=0.03, rd=0.04, tract=0.015),
    'mid':     dict(jit=0.003, shim=0.05, rd=0.07, tract=0.03),
    'high':    dict(jit=0.004, shim=0.07, rd=0.10, tract=0.05),
    'tw1':     dict(jit=0.003, shim=0.02, rd=0.05, tract=0.08),
    'tw2':     dict(jit=0.003, shim=0.02, rd=0.05, tract=0.12),
    'tw3':     dict(jit=0.003, shim=0.02, rd=0.08, tract=0.16),
    'm6':      dict(jit=0.003, shim=0.02, rd=0.05, tract=0.09, modes=6),
    'm10':     dict(jit=0.003, shim=0.02, rd=0.05, tract=0.07, modes=10),
    'wf1':     dict(jit=0.003, shim=0.02, rd=0.03, tract=0.02, rk=0.06, rg=0.06),
    'wf2':     dict(jit=0.003, shim=0.02, rd=0.03, tract=0.02, rk=0.10, rg=0.10),
    'wf3':     dict(jit=0.003, shim=0.02, rd=0.03, tract=0.03, rk=0.15, rg=0.15),
    'wf1a3':   dict(jit=0.003, shim=0.02, rd=0.03, tract=0.02, rk=0.06, rg=0.06, ah=0.3),
    'wf1a6':   dict(jit=0.003, shim=0.02, rd=0.03, tract=0.02, rk=0.06, rg=0.06, ah=0.6),
    'wf2a3':   dict(jit=0.003, shim=0.02, rd=0.03, tract=0.02, rk=0.10, rg=0.10, ah=0.3),
    'wf2a6':   dict(jit=0.003, shim=0.02, rd=0.03, tract=0.02, rk=0.10, rg=0.10, ah=0.6),
}


def pink(n, fs, rng, flo=0.5, fhi=40.0):
    """1/f noise (power ~ 1/f between flo and fhi, smooth roll-off outside), unit std."""
    m = 1 << int(np.ceil(np.log2(n)))
    f = np.fft.rfftfreq(m, 1 / fs)
    X = rng.standard_normal(len(f)) + 1j * rng.standard_normal(len(f))
    g = 1 / np.sqrt(np.maximum(f, flo))                      # 1/f power
    g /= np.sqrt(1 + (f / fhi) ** 4)                          # gentle top roll-off
    g[f < flo] *= (f[f < flo] / flo) ** 2                     # no DC drift
    y = np.fft.irfft(X * g, m)[:n]
    return y / np.std(y)


def modulators(d, seed):
    rng = np.random.default_rng(seed)
    fc = 1000.0; nc = int(N_SAMPLES / SR * fc) + 2
    tc = np.arange(nc) / fc; t = np.arange(N_SAMPLES) / SR
    up = lambda y: np.interp(t, tc, y)
    JM = up(d['jit'] * pink(nc, fc, rng))
    SM = up(d['shim'] * pink(nc, fc, rng))
    RM = up(d['rd'] * pink(nc, fc, rng))
    KM = up(d.get('rk', 0.0) * pink(nc, fc, rng))
    GM = up(d.get('rg', 0.0) * pink(nc, fc, rng))
    AM = up(np.exp(d.get('ah', 0.0) * pink(nc, fc, rng)))          # breath-noise level drift (log-normal)
    nf = N_SAMPLES // HOP + 1
    nm = d.get('modes', 3)
    TW = np.stack([d['tract'] * pink(nf, SR / HOP, rng) for _ in range(nm)], 1)  # [frames, modes]
    return JM, SM, RM, TW, KM, GM, AM


def apply_tract(b, TW):
    areas = b['areas']
    nfr, n = areas.shape
    x = (np.arange(n) + 0.5) / n
    modes = np.stack([np.cos(np.pi * (m + 1) * x) for m in range(TW.shape[1])], 0)  # [modes, n]
    out = dict(b)
    out['areas'] = areas * np.exp(TW[:nfr] @ modes)
    return out


def render3(b, ah_k, af_k, br_k, mods, seed=7):
    JM, SM, RM, _, KM, GM, AM = mods
    m = np.clip(b['AV'] / 0.6, 0, 1)
    breath = s_smooth(((m < 0.05) & (b['AH'] > 0.06)).astype(float), 10)
    AH = b['AH'] * 0.02 * (1 + (ah_k - 1) * m) * (1 + (br_k - 1) * breath)
    AH = s_smooth(AH, 10) * AM
    AF = s_smooth(b['AF'] * af_k, 1.5)
    bj, blen, barea = sinus_spec(b['n'])
    y = synth_tube3(b['areas'], HOP, b['f0'], b['AV'], AH, AF, b['NPOS'], b['RD'],
                    0.002, 0.015, 0.02, seed, bj, blen, barea, JM, SM, RM, KM, GM)
    return sosfilt(butter(2, 70, 'high', fs=SR, output='sos'), y)


def make3(voice, d, b0, seed=11):
    V = VOICES[voice]
    mods = modulators(d, seed)
    b = apply_tract(b0, mods[3])
    fmin, fmax = (75, 500) if voice == 'baritone' else (150, 900)
    y = render3(b, 1.0, 1.0, 1.0, mods)
    vow = seg_rms(y, b['segs'], lambda s: s['kind'] == 'V')
    bur = seg_rms(y, b['segs'], lambda s: s.get('AF', 0) > 0)
    af_k = vow * 10 ** (-18 / 20) / max(bur, 1e-9)
    br = seg_rms(y, b['segs'], lambda s: s['kind'] == 'SIL' and s['AH'] > 0.08)
    br_k = vow * 10 ** (-28 / 20) / max(br, 1e-9)
    ah_k = 1.0
    for it in range(5):
        y = render3(b, ah_k, af_k, br_k, mods)
        jit, shim, hnr = praat_measures(y, b['segs'], fmin, fmax)
        if abs(hnr - V['hnr']) < 0.7:
            break
        ah_k = float(np.clip(ah_k * 10 ** ((hnr - V['hnr']) / 20), 0.02, 50))
    return y / np.max(np.abs(y)), dict(jitter=round(jit, 2), shimmer=round(shim, 2), hnr=round(hnr, 1))


def measure(x, voice):
    lo, hi = P.RANGE[voice]
    ft = P.features(x, lo, hi)
    return H.analyse(x, ft), P.stats(ft)


if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if not a.startswith('--')] or list(VARIANTS)
    path = os.path.join(HERE, '..', 'renders', 'shimmer_ab.json')
    res = json.load(open(path)) if os.path.exists(path) else {}
    for voice in ('baritone', 'woman'):
        b0 = None
        for name in names:
            if f'{voice} {name}' in res and '--force' not in sys.argv:
                continue
            b0 = b0 or build(voice)
            t0 = time.time()
            y, pr = make3(voice, VARIANTS[name], b0)
            peq = T2.peq(y, 3000, 3.0, 0.9)                      # same presence EQ as tube_ab2's saved files
            np.save(os.path.join(OUT, f'tube3_{voice}_{name}.npy'), peq.astype(np.float32))
            hm, pm = measure(peq / np.max(np.abs(peq)), voice)
            res[f'{voice} {name}'] = dict(depths=VARIANTS[name], praat=pr, harm=hm,
                                         perf={k: pm[k] for k in ('flux_db', 'flux_shape_db', 'tilt_frame_std_db',
                                                                  'drift_below3hz_cents', 'fine_above12hz_cents',
                                                                  'swell_level_std_db')})
            f = [hm[bd]['flicker_resid_db'] for bd in ('0-1k', '1-2k', '2-4k', '4-8k')]
            c = [hm[bd]['resid_coherence'] for bd in ('0-1k', '1-2k', '2-4k', '4-8k')]
            print(f'{voice:8s} {name:6s} {time.time() - t0:5.0f}s  praat {pr}  flicker {f}  coh {c}  '
                  f'flux {pm["flux_db"]}', flush=True)
            json.dump(res, open(path, 'w'), indent=1)
