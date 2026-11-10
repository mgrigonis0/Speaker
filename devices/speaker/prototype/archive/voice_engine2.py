"""
Voice engine v2: anatomy presets + naturalness upgrades.
New vs v1: breath intakes, phrase-start scoops, phrase-end creak (period doubling),
open-phase F1/B1 shift (source-tract interaction), formant tuning when F0 > F1,
smoothed coarticulation, formant micro-drift, tremor for older voices, per-voice
jitter/shimmer/open quotient/tilt/breathiness/vibrato, non-uniform tract scaling.
"""
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d
import voice_engine as v1
from voice_engine import VOWELS, CONS, DEFAULT, TRANS, cons_dur, resolve_formants, second_order

SR = v1.SR
T = 1.0 / SR

# ------------------------------------------------------------- anatomy presets
# fscale: F1/F2/F3 multipliers vs adult-male tract (Peterson & Barney ratios)
PRESETS = {
    'baritone': dict(label='Young man, baritone', transpose=0, fscale=(1.0, 1.0, 1.0),
                     F4=3500, F5=4500, bw=1.0, oq=0.58, tilt=0.34, breath=1.0,
                     jitter=0.005, shimmer=0.03, vib_rate=5.6, vib_depth=32,
                     tremor=(0, 0, 5), creak=0.35, cscale=1.0, sf_boost=0.0),
    'bass': dict(label='Deep bass man', transpose=-12, fscale=(0.93, 0.94, 0.93),
                 F4=3250, F5=4150, bw=0.95, oq=0.55, tilt=0.36, breath=0.9,
                 jitter=0.005, shimmer=0.03, vib_rate=5.2, vib_depth=35,
                 tremor=(0, 0, 5), creak=0.5, cscale=1.05, sf_boost=4.0),
    'old_man': dict(label='Older man, ~75', transpose=0, fscale=(0.96, 0.98, 0.98),
                    F4=3450, F5=4450, bw=1.1, oq=0.66, tilt=0.48, breath=2.4,
                    jitter=0.012, shimmer=0.06, vib_rate=4.6, vib_depth=60,
                    tremor=(15, 0.08, 5.2), creak=0.5, cscale=1.12, sf_boost=0.0),
    'woman': dict(label='Young woman', transpose=12, fscale=(1.17, 1.17, 1.16),
                  F4=4200, F5=5000, bw=1.15, oq=0.68, tilt=0.45, breath=2.2,
                  jitter=0.005, shimmer=0.035, vib_rate=6.0, vib_depth=45,
                  tremor=(0, 0, 5), creak=0.0, cscale=1.0, sf_boost=0.0),
    'old_woman': dict(label='Older woman, ~75', transpose=12, fscale=(1.12, 1.13, 1.13),
                      F4=4100, F5=4900, bw=1.2, oq=0.70, tilt=0.50, breath=2.6,
                      jitter=0.010, shimmer=0.06, vib_rate=4.5, vib_depth=80,
                      tremor=(18, 0.10, 5.0), creak=0.2, cscale=1.12, sf_boost=0.0),
    'child': dict(label='Child, ~8', transpose=12, fscale=(1.40, 1.33, 1.33),
                  F4=4700, F5=5600, bw=1.2, oq=0.66, tilt=0.42, breath=1.8,
                  jitter=0.004, shimmer=0.03, vib_rate=5.8, vib_depth=12,
                  tremor=(0, 0, 5), creak=0.0, cscale=1.15, sf_boost=0.0),
}


# ------------------------------------------------------------- DSP core v2
@njit(cache=True)
def synth_core2(f0, AV, AH, AF, FF, FB, OQ, TILT, F1, F2, F3, B1, B2, B3,
                F4, B4, F5, B5, FNZ, DI, jit_sd, shim_sd, dF1, dB1, seed):
    np.random.seed(seed)
    n = f0.shape[0]
    out = np.zeros(n); fric = np.zeros(n)
    phase = 0.0; jit = 1.0; shim = 1.0; odd = False
    ty = 0.0
    np1 = 0.0; np2 = 0.0; zx1 = 0.0; zx2 = 0.0
    r = np.zeros((5, 2)); fr1 = 0.0; fr2 = 0.0
    for i in range(n):
        di = DI[i]
        per = 1.0 + (0.15 * di if odd else -0.15 * di)
        phase += f0[i] * jit / per * T
        if phase >= 1.0:
            phase -= 1.0
            odd = not odd
            jit = 1.0 + jit_sd * np.random.randn()
            shim = 1.0 + shim_sd * np.random.randn()
        oq = OQ[i]
        x = phase / oq
        if x < 1.0:
            g = 2.0 * x - 3.0 * x * x
            u = x * x - x * x * x
            open_ = 1.0
        else:
            g = 0.0; u = 0.0; open_ = 0.0
        amp = shim * ((1.0 - 0.7 * di) if odd else 1.0)
        v = AV[i] * amp * g
        a = TILT[i]
        ty = (1.0 - a) * v + a * ty
        nz = np.random.randn()
        gate = (0.3 + 0.7 * (u / 0.148)) if AV[i] > 0.05 else 1.0
        e = ty + AH[i] * nz * gate
        A, Bc, C = v1._coef(270.0, 100.0)
        y = A * e + Bc * np1 + C * np2
        np2 = np1; np1 = y
        A, Bc, C = v1._coef(FNZ[i], 100.0)
        s = (y - Bc * zx1 - C * zx2) / A
        zx2 = zx1; zx1 = y
        for k in range(5):
            if k == 0:   # open glottis raises F1 and widens B1 (Klatt delta formants)
                A, Bc, C = v1._coef(F1[i] + dF1 * open_ * AV[i], B1[i] + dB1 * open_)
            elif k == 1:
                A, Bc, C = v1._coef(F2[i], B2[i])
            elif k == 2:
                A, Bc, C = v1._coef(F3[i], B3[i])
            elif k == 3:
                A, Bc, C = v1._coef(F4, B4)
            else:
                A, Bc, C = v1._coef(F5, B5)
            yk = A * s + Bc * r[k, 0] + C * r[k, 1]
            r[k, 1] = r[k, 0]; r[k, 0] = yk
            s = yk
        out[i] = s
        A, Bc, C = v1._coef(FF[i], FB[i])
        yf = A * (AF[i] * np.random.randn()) + Bc * fr1 + C * fr2
        fr2 = fr1; fr1 = yf
        fric[i] = yf
    return out, fric


# ------------------------------------------------------------- score -> segments
def build_segments2(syllables, notes, b2t, cscale=1.0, seed=0):
    rng = np.random.default_rng(seed)
    segs = []
    t_cursor = 0.0
    phrase_starts, phrase_ends = [], []

    def add(t0, t1, kind, **p):
        if t1 - t0 <= 1e-4:
            return
        d = dict(DEFAULT); d.update(p); d['t0'] = t0; d['t1'] = t1; d['kind'] = kind
        segs.append(d)

    def cdur(names):
        return cons_dur(names) * cscale

    for i, (txt, onset, vow, coda, nidx, gdb) in enumerate(syllables):
        human = rng.normal(0, 0.008)                    # tiny timing humanisation
        s = b2t(notes[nidx[0]][0]) + human
        e = b2t(notes[nidx[-1]][0] + notes[nidx[-1]][1])
        on_start = s - cdur(onset)
        gap = on_start - t_cursor
        if gap > 1e-3:
            if segs:   # release breath after the previous phrase
                br = min(0.12, gap)
                add(t_cursor, t_cursor + br, 'SIL', AH=0.05)
                t_cursor += br
            if gap > 0.6:   # breath intake before a new phrase
                bi0 = max(t_cursor, on_start - 0.48)
                add(t_cursor, bi0, 'SIL')
                add(bi0, on_start - 0.09, 'SIL', AH=0.11, F=(520, 1450, 2500), B=(250, 300, 350))
                add(on_start - 0.09, on_start, 'SIL')
                phrase_starts.append(nidx[0])
            else:
                add(t_cursor, on_start, 'SIL')
        t = on_start
        for c in onset:
            for sub in CONS[c]:
                p = {k: v for k, v in sub.items() if k != 'dur'}
                d = sub['dur'] * cscale
                add(t, t + d, 'C', vowel_ref=vow, **p)
                t += d
        nxt = syllables[i + 1] if i + 1 < len(syllables) else None
        if nxt is not None:
            ns = b2t(notes[nxt[4][0]][0]) - cdur(nxt[1])
            contiguous = ns - e < 0.06
        else:
            contiguous = False
        end = ns if contiguous else e
        if not contiguous:
            phrase_ends.append(end)
        Dc = cdur(coda)
        v0, v1_ = s, end - Dc
        g = 10 ** (gdb / 20.0)
        loud = gdb > 0
        vp = dict(AV=g, AH=0.025, OQ=-0.06 if loud else 0.0, TILT=-0.08 if loud else 0.0)
        V = VOWELS[vow]
        if 'F_end' in V:
            split = max(v0 + 0.6 * (v1_ - v0), v1_ - 0.18)
            add(v0, split, 'V', F=V['F'], **vp)
            add(split, v1_, 'V', F=V['F_end'], **vp)
        else:
            add(v0, v1_, 'V', F=V['F'], **vp)
        t = v1_
        next_vowel = nxt[2] if nxt is not None else vow
        for c in coda:
            for sub in CONS[c]:
                p = {k: v for k, v in sub.items() if k != 'dur'}
                d = sub['dur'] * cscale
                add(t, t + d, 'C', vowel_ref=next_vowel, **p)
                t += d
        t_cursor = t
    add(t_cursor, t_cursor + 0.15, 'SIL', AH=0.04)
    add(t_cursor + 0.15, t_cursor + 60.0, 'SIL')
    if syllables and 0 not in phrase_starts:
        phrase_starts.insert(0, syllables[0][4][0])
    return segs, phrase_starts, phrase_ends


def tracks2(segs, n, P):
    # vowel/consonant OQ & TILT are stored as offsets from the preset base
    for s in segs:
        s['OQ'] = P['oq'] + (s['OQ'] if s['kind'] == 'V' else 0.0) if abs(s['OQ']) < 0.3 else P['oq']
        s['TILT'] = P['tilt'] + (s['TILT'] if s['kind'] == 'V' else 0.0) if abs(s['TILT']) < 0.3 else P['tilt']
    tr = v1.tracks_from_segments(segs, n)
    # coarticulation: smooth formant/bandwidth paths into S-curves
    w = int(0.022 * SR)
    for k in ('F1', 'F2', 'F3', 'B1', 'B2', 'B3', 'FNZ'):
        tr[k] = uniform_filter1d(tr[k], w)
    for k in ('AV', 'AH'):
        tr[k] = uniform_filter1d(tr[k], int(0.004 * SR))
    # anatomy: non-uniform tract scaling and bandwidths
    fs = P['fscale']
    tr['F1'] *= fs[0]; tr['F2'] *= fs[1]; tr['F3'] *= fs[2]
    tr['FNZ'] *= fs[1]; tr['FF'] *= fs[2]
    for k in ('B1', 'B2', 'B3'):
        tr[k] *= P['bw']
    return tr


def f0_track2(notes, syllables, b2t, n, P, phrase_starts, seed=3):
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    starts_syll = {syl[4][0]: cons_dur(syl[1]) * P['cscale'] for syl in syllables}
    tp = P['transpose'] * 100.0
    switch = []
    for j, (b, d, m) in enumerate(notes):
        ts = b2t(b) - (starts_syll.get(j, 0.0) + 0.01)
        c = m * 100.0 + tp
        if j in phrase_starts:          # scoop up into phrase-initial notes
            switch.append((ts, c - 90.0))
            switch.append((b2t(b) + 0.03, c))
        else:
            switch.append((ts, c))
    target = np.full(n, switch[0][1])
    for ts, c in switch:
        target[t >= ts] = c
    cents = second_order(target, 34.8, 0.5422)
    for k in range(1, len(switch)):
        dlt = switch[k][1] - switch[k - 1][1]
        if abs(dlt) > 1 and abs(dlt) != 90.0:
            amp = -np.sign(dlt) * min(22.0, abs(dlt) * 0.12)
            cents += amp * np.exp(-0.5 * ((t - (switch[k][0] - 0.05)) / 0.022) ** 2)
    for j, (b, d, m) in enumerate(notes):
        t0, t1 = b2t(b), b2t(b + d)
        if t1 - t0 < 0.7:
            continue
        idx = (t >= t0) & (t < t1)
        tl = t[idx] - t0; L = t1 - t0
        depth = P['vib_depth'] * (1.25 if j == len(notes) - 1 else 1.0)
        onset_delay = 0.3 if P['vib_depth'] > 20 else 0.6
        ramp = np.clip((tl - onset_delay) / 0.4, 0, 1) * np.clip((L - tl) / 0.08, 0, 1)
        rate = P['vib_rate'] * (1 + 0.1 * np.clip((tl - (L - 0.35)) / 0.35, 0, 1))
        rate = rate * (1 + 0.04 * np.sin(2 * np.pi * 0.7 * tl + rng.uniform(0, 6)))
        ph = 2 * np.pi * np.cumsum(rate) / SR + rng.uniform(0, 2 * np.pi)
        cents[idx] += depth * ramp * np.sin(ph)
    fine = sosfilt(butter(2, [10, 25], 'band', fs=SR, output='sos'), rng.standard_normal(n))
    fine *= 3.0 / (fine.std() + 1e-9)
    drift = sosfilt(butter(2, 1.0, 'low', fs=SR, output='sos'), rng.standard_normal(n))
    drift *= 4.0 / (drift.std() + 1e-9)
    cents += fine + drift
    tc, ta, trt = P['tremor']
    trem = np.sin(2 * np.pi * trt * t + 0.3 * np.sin(2 * np.pi * 0.4 * t))
    cents += tc * trem
    return 440.0 * 2 ** ((cents / 100.0 - 69) / 12.0), ta * trem


def render_voice2(syllables, notes, b2t, n, preset, ah_scale=1.0, fric_gain=1.0,
                  seed=11, final_fade=1.4, breath_k=1.0):
    P = PRESETS[preset]
    segs, pstarts, pends = build_segments2(syllables, notes, b2t, P['cscale'], seed)
    segs = resolve_formants(segs)
    tr = tracks2(segs, n, P)
    f0, amp_trem = f0_track2(notes, syllables, b2t, n, P, pstarts)
    t = np.arange(n) / SR
    # formant micro-drift (articulators are never perfectly still)
    for k, sd in (('F1', 0.012), ('F2', 0.010), ('F3', 0.008)):
        dr = sosfilt(butter(2, 3.0, 'low', fs=SR, output='sos'), np.random.default_rng(len(k) + seed).standard_normal(n))
        tr[k] *= 1 + sd * dr / (dr.std() + 1e-9)
    # formant tuning: when F0 rises past F1, open the jaw so R1 sits just above F0
    voiced = tr['AV'] > 0.5
    tuned = np.minimum(np.maximum(tr['F1'], 1.05 * f0), 1150.0)
    raised = voiced & (tuned > tr['F1'] + 1)
    tr['F1'] = np.where(voiced, tuned, tr['F1'])
    tr['F2'] = np.where(raised, tr['F2'] * 1.04, tr['F2'])   # R2 follows a little
    # phrase-end creak (period doubling) over the last ~180 ms of each phrase
    DI = np.zeros(n)
    for pe in pends:
        w = (t > pe - 0.22) & (t < pe)
        DI[w] = P['creak'] * np.clip((t[w] - (pe - 0.22)) / 0.12, 0, 1)
    # amplitude tremor + final decrescendo
    tr['AV'] *= 1 + amp_trem
    tend = b2t(notes[-1][0] + notes[-1][1])
    fade = np.clip((tend - t) / final_fade, 0, 1) ** 1.3
    fade[t < tend - final_fade] = 1.0
    tr['AV'] *= fade
    tr['OQ'] += (1 - fade) * 0.10 * (t < tend)
    tr['TILT'] = np.clip(tr['TILT'] + (1 - fade) * 0.18 * (t < tend), 0, 0.92)
    # breathiness (preset + HNR calibration) applies only while the folds are voicing;
    # breath intakes, releases and stop aspiration keep their calibrated level
    m = np.clip(tr['AV'] / 0.6, 0, 1)
    AH = tr['AH'] * ah_scale * (1.0 + (P['breath'] * breath_k - 1.0) * m)
    v, fr = synth_core2(f0, tr['AV'], AH, tr['AF'], tr['FF'], tr['FB'], tr['OQ'], tr['TILT'],
                        tr['F1'], tr['F2'], tr['F3'], tr['B1'], tr['B2'], tr['B3'],
                        float(P['F4']), 200.0 * P['bw'], float(P['F5']), 300.0 * P['bw'],
                        tr['FNZ'], DI, P['jitter'], P['shimmer'], 35.0, 60.0, seed)
    fr = sosfilt(butter(2, 1100, 'high', fs=SR, output='sos'), fr)
    return v, fr, segs, tr, f0
