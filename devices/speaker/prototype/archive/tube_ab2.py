"""Tube engine v2 render + pass/fail tests (criteria fixed before building):
1 no clicks except intended stop releases  2 harmonics visible to >= 6 kHz with dark gaps
3 a spectral dip in 4-6 kHz  4 harmonic loudness swings with vibrato (vs real soprano)
5 Praat jitter/shimmer/HNR inside the real-singer ranges  6 the user's ears."""
import os, sys, copy, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d, median_filter
from scipy.signal import butter, sosfilt, sosfiltfilt
import parselmouth

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import voice_engine2 as ve2
from voice_engine import VOWELS, resolve_formants
from tube_engine import SR, n_sections
from tube_engine2 import fit_shape2, constrict2, synth_tube2, sinus_spec
from tube_ab import (notes, syllables, b2t, N_SAMPLES, HOP, CONS_T, STOPS, praat_measures,
                     seg_rms, peq, wet, ltas, OUT)

BOB = 0.10        # pharynx log-area swing with vibrato (larynx bob)
TREM = 1.0        # scale of the amplitude tremor from f0_track2
VOICES = {'baritone': dict(length=16.9, epi=1.2, rd=1.0, hnr=24.0),
          'woman': dict(length=14.1, epi=0.9, rd=1.4, hnr=23.0)}


def s_smooth(x, ms, axis=0):
    """two box passes = S-shaped transitions (no corners)."""
    w = max(1, int(ms / 1000 * SR))
    return uniform_filter1d(uniform_filter1d(x, w, axis=axis), w, axis=axis)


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
        tt_c = 0.03
        if s['kind'] == 'C' and s.get('ph') in STOPS:
            base = fit_shape2(np.array(VOWELS[s['vowel_ref']]['F']) * fs, n, V['epi'])[0]
            A, p = constrict2(base, STOPS[s['ph']], 0.01 if s['sub'] == 0 else 0.08)
            tt_c = 0.018 if s['sub'] == 0 else 0.004          # close smoothly, release fast
            if s['sub'] > 0:
                npos[int(s['t0'] * SR):int(s['t1'] * SR) + 1] = p + 1
        elif s['kind'] == 'C' and s.get('ph') == 'FLAP':
            A, _ = constrict2(fit_shape2(np.array(s['F']) * fs, n, V['epi'])[0], 'alveolar', 0.25)
            tt_c = 0.012
        else:
            A = fit_shape2(np.array(s['F']) * fs, n, V['epi'])[0]
        tt = min(tt_c, (s['t1'] - s['t0']) / 2.2)
        xs += [s['t0'] + tt, s['t1'] - tt]; shapes += [A, A]
    xs = np.array(xs); shapes = np.log(np.array(shapes))
    tf = (np.arange(N_SAMPLES // HOP + 1) * HOP) / SR
    idx = np.clip(np.searchsorted(xs, tf) - 1, 0, len(xs) - 2)
    w = np.clip((tf - xs[idx]) / np.maximum(xs[idx + 1] - xs[idx], 1e-9), 0, 1)[:, None]
    logA = shapes[idx] * (1 - w) + shapes[idx + 1] * w
    logA = uniform_filter1d(uniform_filter1d(logA, 4, axis=0), 4, axis=0)
    # larynx bob with vibrato: the pharynx widens/narrows a little each vibrato cycle
    cents = 1200 * np.log2(f0 / 440.0)
    vib = sosfiltfilt(butter(2, [3.5, 9], 'band', fs=SR, output='sos'), cents)
    vib = vib / (np.percentile(np.abs(vib), 99) + 1e-9)
    e = int(round(2.0 / (35000.0 / (2 * SR))))
    logA[:, e:e + 12] += BOB * np.clip(vib[(tf * SR).astype(int).clip(0, N_SAMPLES - 1)], -1, 1)[:, None]
    areas = np.exp(logA)
    rd = V['rd'] + (tr['OQ'] - P['oq']) * 2.5
    tend = b2t(notes[-1][0] + notes[-1][1]); t = np.arange(N_SAMPLES) / SR
    fade = np.clip((tend - t) / 1.4, 0, 1) ** 1.3; fade[t < tend - 1.4] = 1.0
    from scipy.ndimage import grey_closing
    av = grey_closing(tr['AV'], size=int(0.03 * SR))      # bridge 2-7 ms builder gaps: voice must not cut out mid-phrase
    AV = s_smooth(av * (1 + TREM * amp_trem) * fade, 8)          # S-shaped onsets/offsets (~16 ms)
    from scipy.signal import lfilter
    a = np.exp(-1 / (0.035 * SR))
    av_lag = lfilter([1 - a], [1, -a], AV)                 # lags the onset by ~35 ms
    rd = rd + 1.2 * (1 - np.clip(av_lag / 0.45, 0, 1))     # pulse starts soft and sharpens as the voice settles
    return dict(areas=areas, f0=f0, AV=AV, AH=tr['AH'], AF=tr['AF'], NPOS=npos, RD=rd, segs=segs, n=n)


def render(b, ah_k, af_k, br_k=1.0, seed=7):
    m = np.clip(b['AV'] / 0.6, 0, 1)
    breath = s_smooth(((m < 0.05) & (b['AH'] > 0.06)).astype(float), 10)   # smooth mask: no step
    AH = b['AH'] * 0.02 * (1 + (ah_k - 1) * m) * (1 + (br_k - 1) * breath)
    AH = s_smooth(AH, 10)
    AF = s_smooth(b['AF'] * af_k, 1.5)
    bj, blen, barea = sinus_spec(b['n'])
    y = synth_tube2(b['areas'], HOP, b['f0'], b['AV'], AH, AF, b['NPOS'], b['RD'],
                    0.002, 0.015, 0.02, seed, bj, blen, barea)
    return sosfilt(butter(2, 70, 'high', fs=SR, output='sos'), y)


def make(voice):
    b = build(voice); V = VOICES[voice]
    fmin, fmax = (75, 500) if voice == 'baritone' else (150, 900)
    y = render(b, 1.0, 1.0)
    vow = seg_rms(y, b['segs'], lambda s: s['kind'] == 'V')
    bur = seg_rms(y, b['segs'], lambda s: s.get('AF', 0) > 0)
    af_k = vow * 10 ** (-18 / 20) / max(bur, 1e-9)
    br = seg_rms(y, b['segs'], lambda s: s['kind'] == 'SIL' and s['AH'] > 0.08)
    br_k = vow * 10 ** (-28 / 20) / max(br, 1e-9)
    ah_k = 1.0
    for it in range(5):
        y = render(b, ah_k, af_k, br_k)
        jit, shim, hnr = praat_measures(y, b['segs'], fmin, fmax)
        if abs(hnr - V['hnr']) < 0.7:
            break
        ah_k = float(np.clip(ah_k * 10 ** ((hnr - V['hnr']) / 20), 0.02, 50))
    print(f'  {voice}: Praat HNR {hnr:.1f} dB, jitter {jit:.2f}%, shimmer {shim:.2f}%')
    return y / np.max(np.abs(y)), b


# ------------------------------------------------------------------ tests
def clicks(y, segs, thr=8.0):
    d2 = np.diff(y, 2); e = np.convolve(d2 ** 2, np.ones(44) / 44, 'same')
    r = 10 * np.log10(e / (median_filter(e, size=1323) + 1e-12) + 1e-12)
    out, i = [], 0
    while i < len(r):
        if r[i] > thr:
            j = i + int(np.argmax(r[i:i + 220]))
            t = j / SR
            lab = next((f"{s['kind']}:{s.get('ph','')}{s.get('sub','')}" for s in segs if s['t0'] <= t < s['t1']), '?')
            out.append((round(t, 3), lab, round(float(r[j]), 1))); i = j + 441
        else:
            i += 1
    return out


def harmonic_tests(x, lo, hi):
    """harmonic-vs-gap contrast per band, 4-6.5 kHz dip depth, vibrato-synchronous harmonic AM."""
    snd = parselmouth.Sound(x, SR); pt = snd.to_pitch_ac(0.005, lo, hi)
    f0 = pt.selected_array['frequency']; ts = pt.xs()
    con = {b: [] for b in ((2000, 4000), (4000, 6000), (6000, 8000))}
    amp_series, cents_series, spec_acc = [], [], None
    for t, f in zip(ts, f0):
        s = int(t * SR); L = int(3 * SR / max(f, 80)) if f > 0 else 0
        if f <= 0 or s - L < 0 or s + L > len(x):
            amp_series.append(None); cents_series.append(None); continue
        n = 1 << 15
        X = 20 * np.log10(np.abs(np.fft.rfft(x[s - L:s + L] * np.hanning(2 * L), n)) + 1e-9)
        fq = np.fft.rfftfreq(n, 1 / SR)
        spec_acc = X if spec_acc is None else np.logaddexp(spec_acc * 0.2302585, X * 0.2302585) / 0.2302585
        for (a, b) in con:
            pk, gp = [], []
            for m in range(1, int(8500 / f)):
                if a <= m * f < b:
                    pk.append(X[(fq > m * f * 0.95) & (fq < m * f * 1.05)].max())
                    gp.append(X[(fq > (m + 0.4) * f) & (fq < (m + 0.6) * f)].mean())
            if pk:
                con[(a, b)].append(np.mean(pk) - np.mean(gp))
        hs = [X[(fq > m * f * 0.92) & (fq < m * f * 1.08)].max() for m in range(2, 9)]
        amp_series.append(np.array(hs) - np.mean(hs)); cents_series.append(1200 * np.log2(f / 440))
    contrast = {f'{a // 1000}-{b // 1000}k': round(float(np.mean(v)), 1) if v else None for (a, b), v in con.items()}
    fq = np.fft.rfftfreq(1 << 15, 1 / SR)
    env = uniform_filter1d(spec_acc, 400)                          # ~540 Hz smoothing
    m = (fq > 3500) & (fq < 7000)
    dip = float(np.max(env[m]) - np.min(env[(fq > 4000) & (fq < 6500)]))
    # vibrato-synchronous harmonic AM: within long voiced runs, band-pass harmonic levels at 3.5-9 Hz
    am = []
    run_a, run_c = [], []
    for a_, c_ in list(zip(amp_series, cents_series)) + [(None, None)]:
        if a_ is not None:
            run_a.append(a_); run_c.append(c_)
        else:
            if len(run_a) > 120:
                A = np.array(run_a); C = np.array(run_c)
                sos = butter(2, [3.5, 9], 'band', fs=200, output='sos')
                Cb = sosfiltfilt(sos, C - C.mean())
                if np.std(Cb) > 5:                                  # only runs with real vibrato
                    Ab = sosfiltfilt(sos, A - A.mean(0), axis=0)
                    am.append(float(np.mean(np.std(Ab, axis=0))))
            run_a, run_c = [], []
    return contrast, round(dip, 1), (round(float(np.mean(am)), 2) if am else None)


if __name__ == '__main__':
    st, en = int(b2t(-1.0) * SR), int((b2t(6.0) + 1.2) * SR)
    gap = np.zeros((int(0.8 * SR), 2)); parts = []
    for voice in ('baritone', 'woman'):
        y, b = make(voice)
        np.save(os.path.join(OUT, f'tube2_{voice}.npy'), peq(y, 3000, 3.0, 0.9).astype(np.float32))
        old = np.load(os.path.join(OUT, f'dry_{voice}.npy')).astype(float)
        parts += [wet(old)[st:en], gap, wet(peq(y, 3000, 3.0, 0.9))[st:en], gap]
        print(f'  {voice} clicks >8 dB:', clicks(y, b['segs']))
        lo, hi = (75, 500) if voice == 'baritone' else (150, 900)
        print(f'  {voice} tube2 harmonic contrast / dip / vibrato-AM:', harmonic_tests(y, lo, hi))
        print(f'  {voice} LTAS:', list(ltas(y)))
    for name, p, lo, hi in [('REAL soprano', 'real/soprano-E4.wav', 200, 600), ('REAL female', 'real/singing-female.wav', 150, 900),
                            ('REAL male', 'real/vignesh.wav', 75, 500)]:
        x = wavfile.read(os.path.join(HERE, p))[1].astype(float); x /= np.max(np.abs(x))
        print(f'  {name} harmonic contrast / dip / vibrato-AM:', harmonic_tests(x, lo, hi))
    ab = np.concatenate(parts)
    p = os.path.join(OUT, 'tube2_ab_good_day.wav')
    wavfile.write(p, SR, (np.clip(ab, -1, 1) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-b:a', '192k', p[:-4] + '.mp3'], check=True)
    print('wrote', p[:-4] + '.mp3')
