"""
Anatomy-informed singing voice engine (Klatt-style cascade/parallel formant synth).
Parameters come from the research doc: adult male tract (~16.9 cm), Peterson & Barney
male formants, Klatt bandwidths, KLGLOTT-style glottal pulse with open quotient and tilt,
jitter ~0.5%, shimmer ~3%, flow-gated aspiration, nasal pole/zero, parallel frication,
Saitou-style F0 overshoot + preparation, delayed vibrato, consonants ending on the note-on.
"""
import numpy as np
from numba import njit

SR = 44100
T = 1.0 / SR


# ---------------------------------------------------------------- DSP core
@njit(cache=True)
def _coef(F, B):
    C = -np.exp(-2.0 * np.pi * B * T)
    Bc = 2.0 * np.exp(-np.pi * B * T) * np.cos(2.0 * np.pi * F * T)
    A = 1.0 - Bc - C
    return A, Bc, C


@njit(cache=True)
def synth_core(f0, AV, AH, AF, FF, FB, OQ, TILT, F1, F2, F3, B1, B2, B3,
               F4, B4, F5, B5, FNZ, seed):
    np.random.seed(seed)
    n = f0.shape[0]
    out = np.zeros(n)
    fric = np.zeros(n)
    phase = 0.0
    jit = 1.0
    shim = 1.0
    ty = 0.0
    # states: nasal pole, nasal zero (x1,x2), R1..R5, fric resonator
    np1 = 0.0; np2 = 0.0
    zx1 = 0.0; zx2 = 0.0
    r = np.zeros((5, 2))
    fr1 = 0.0; fr2 = 0.0
    for i in range(n):
        f = f0[i] * jit
        phase += f * T
        if phase >= 1.0:
            phase -= 1.0
            jit = 1.0 + 0.005 * np.random.randn()      # ~0.5% jitter
            shim = 1.0 + 0.03 * np.random.randn()      # ~3% shimmer
        oq = OQ[i]
        x = phase / oq
        if x < 1.0:
            g = 2.0 * x - 3.0 * x * x                  # flow derivative, abrupt closure
            u = x * x - x * x * x                      # flow (for noise gating)
        else:
            g = 0.0
            u = 0.0
        v = AV[i] * shim * g
        a = TILT[i]
        ty = (1.0 - a) * v + a * ty                    # spectral tilt (return phase)
        nz = np.random.randn()
        if AV[i] > 0.05:
            gate = 0.3 + 0.7 * (u / 0.148)
        else:
            gate = 1.0
        e = ty + AH[i] * nz * gate

        # nasal pole (270 Hz) then nasal zero (FNZ); equal -> cancel
        A, Bc, C = _coef(270.0, 100.0)
        y = A * e + Bc * np1 + C * np2
        np2 = np1; np1 = y
        A, Bc, C = _coef(FNZ[i], 100.0)
        z = (y - Bc * zx1 - C * zx2) / A
        zx2 = zx1; zx1 = y
        s = z
        # cascade formants
        for k in range(5):
            if k == 0:
                A, Bc, C = _coef(F1[i], B1[i])
            elif k == 1:
                A, Bc, C = _coef(F2[i], B2[i])
            elif k == 2:
                A, Bc, C = _coef(F3[i], B3[i])
            elif k == 3:
                A, Bc, C = _coef(F4, B4)
            else:
                A, Bc, C = _coef(F5, B5)
            yk = A * s + Bc * r[k, 0] + C * r[k, 1]
            r[k, 1] = r[k, 0]; r[k, 0] = yk
            s = yk
        out[i] = s
        # parallel frication branch
        A, Bc, C = _coef(FF[i], FB[i])
        yf = A * (AF[i] * np.random.randn()) + Bc * fr1 + C * fr2
        fr2 = fr1; fr1 = yf
        fric[i] = yf
    return out, fric


@njit(cache=True)
def second_order(x, w, z):
    """Saitou-style 2nd-order damped response of pitch (cents) to note steps."""
    n = x.shape[0]
    y = np.empty(n)
    yv = x[0]; dv = 0.0
    for i in range(n):
        acc = w * w * (x[i] - yv) - 2.0 * z * w * dv
        dv += acc * T
        yv += dv * T
        y[i] = yv
    return y


# ---------------------------------------------------------------- phonemes (adult male)
VOWELS = {
    'AH': dict(F=(640, 1190, 2390)),
    'AX': dict(F=(540, 1350, 2450)),
    'UH': dict(F=(450, 1030, 2250)),
    'EY': dict(F=(480, 1850, 2550), F_end=(380, 2050, 2650)),
    'AY': dict(F=(720, 1220, 2500), F_end=(420, 1900, 2600)),
    'UW': dict(F=(330, 920, 2250)),
    'OW': dict(F=(520, 900, 2400), F_end=(430, 980, 2300)),
    'IY': dict(F=(280, 2250, 2950)),
}
WIDE = (150, 200, 250)
CONS = {
    'W':    [dict(dur=.075, F=(300, 650, 2200), B=(80, 100, 150), AV=.5)],
    'FLAP': [dict(dur=.032, F=(380, 1650, 2600), AV=.35)],
    'G':    [dict(dur=.055, F=(260, 1900, 2250), B=WIDE, AV=.07),
             dict(dur=.014, F=(300, 1900, 2300), AF=.5, FF=2100, FB=900, AV=.15)],
    'D':    [dict(dur=.065, F=(260, 1700, 2600), B=WIDE, AV=.08),
             dict(dur=.012, F=(300, 1700, 2600), AF=.4, FF=3900, FB=1500, AV=.2)],
    'N':    [dict(dur=.075, F=(260, 1500, 2600), B=(90, 300, 300), AV=.42, FNZ=1750)],
    'S':    [dict(dur=.11, F=(400, 1700, 2600), AF=.6, FF=5800, FB=2600)],
    'T':    [dict(dur=.045, F=(300, 1700, 2600)),
             dict(dur=.010, F=(350, 1700, 2600), AF=.6, FF=4200, FB=2000),
             dict(dur=.040, F='next', AH=.35)],
    'T2':   [dict(dur=.035, F=(300, 1700, 2600)),
             dict(dur=.009, F=(350, 1700, 2600), AF=.5, FF=4200, FB=2000),
             dict(dur=.028, F='next', AH=.30)],
    'M':    [dict(dur=.075, F=(270, 1100, 2300), B=(90, 300, 300), AV=.42, FNZ=1100)],
    'K':    [dict(dur=.050, F=(300, 1900, 2300)),
             dict(dur=.014, F=(320, 1900, 2300), AF=.55, FF=1900, FB=700),
             dict(dur=.030, F='next', AH=.30)],
    'R':    [dict(dur=.080, F=(360, 1150, 1600), B=(80, 100, 120), AV=.55)],
    'L':    [dict(dur=.070, F=(360, 1300, 2700), B=(80, 120, 200), AV=.55)],
}
DEFAULT = dict(B=(60, 90, 130), AV=0.0, AH=0.0, AF=0.0, FF=4000.0, FB=2000.0,
               FNZ=270.0, OQ=0.60, TILT=0.35)
TRANS = dict(F=0.035, B=0.030, AV=0.012, AH=0.006, AF=0.004, FF=0.004, FB=0.004,
             FNZ=0.015, OQ=0.05, TILT=0.05)


def cons_dur(names):
    return sum(sum(s['dur'] for s in CONS[c]) for c in names)


def build_segments(syllables, notes, b2t):
    """syllables: (text, onset[], vowel, coda[], note_idx[], gain_db)"""
    segs = []
    t_cursor = 0.0

    def add(t0, t1, kind, **p):
        if t1 - t0 <= 1e-4:
            return
        d = dict(DEFAULT); d.update(p); d['t0'] = t0; d['t1'] = t1; d['kind'] = kind
        segs.append(d)

    for i, (txt, onset, vow, coda, nidx, gdb) in enumerate(syllables):
        s = b2t(notes[nidx[0]][0])
        e = b2t(notes[nidx[-1]][0] + notes[nidx[-1]][1])
        Do = cons_dur(onset)
        on_start = s - Do
        # silence / breath before onset
        if on_start - t_cursor > 1e-3:
            if segs:
                br = min(0.12, on_start - t_cursor)
                add(t_cursor, t_cursor + br, 'SIL', AH=0.05)
                add(t_cursor + br, on_start, 'SIL')
            else:
                add(t_cursor, on_start, 'SIL')
        t = on_start
        for c in onset:
            for sub in CONS[c]:
                p = {k: v for k, v in sub.items() if k != 'dur'}
                add(t, t + sub['dur'], 'C', vowel_ref=vow, **p)
                t += sub['dur']
        # where does this syllable end?
        nxt = syllables[i + 1] if i + 1 < len(syllables) else None
        if nxt is not None:
            ns = b2t(notes[nxt[4][0]][0]) - cons_dur(nxt[1])
            contiguous = ns - e < 0.06
        else:
            contiguous = False
        end = ns if contiguous else e
        Dc = cons_dur(coda)
        v0, v1 = s, end - Dc
        g = 10 ** (gdb / 20.0)
        loud = gdb > 0
        vp = dict(AV=1.0 * g, AH=0.025, OQ=0.52 if loud else 0.58,
                  TILT=0.26 if loud else 0.34)
        V = VOWELS[vow]
        if 'F_end' in V:
            split = max(v0 + 0.6 * (v1 - v0), v1 - 0.18)
            add(v0, split, 'V', F=V['F'], **vp)
            add(split, v1, 'V', F=V['F_end'], **vp)
        else:
            add(v0, v1, 'V', F=V['F'], **vp)
        t = v1
        next_vowel = nxt[2] if nxt is not None else vow
        for c in coda:
            for sub in CONS[c]:
                p = {k: v for k, v in sub.items() if k != 'dur'}
                add(t, t + sub['dur'], 'C', vowel_ref=next_vowel, **p)
                t += sub['dur']
        t_cursor = t
    # closing breath, then silence to the end of the buffer
    add(t_cursor, t_cursor + 0.15, 'SIL', AH=0.04)
    add(t_cursor + 0.15, t_cursor + 60.0, 'SIL')
    return segs


def resolve_formants(segs):
    prevF = (500, 1500, 2500)
    for s in segs:
        F = s.get('F')
        if isinstance(F, str) and F == 'next':
            s['F'] = VOWELS[s['vowel_ref']]['F']
        elif F is None:
            s['F'] = prevF
        prevF = s['F']
    return segs


def tracks_from_segments(segs, n):
    t = np.arange(n) / SR
    out = {}
    scalar_keys = ['AV', 'AH', 'AF', 'FF', 'FB', 'FNZ', 'OQ', 'TILT']
    for key in ['F1', 'F2', 'F3', 'B1', 'B2', 'B3'] + scalar_keys:
        tr_key = key[0] if key[0] in 'FB' and key[1:].isdigit() else key
        tr = TRANS[tr_key]
        xs, ys = [], []
        for s in segs:
            if key[0] in 'FB' and key[1:].isdigit():
                v = s[key[0]][int(key[1]) - 1]
            else:
                v = s[key]
            dur = s['t1'] - s['t0']
            tt = min(tr, dur / 2.2)
            xs += [s['t0'] + tt, s['t1'] - tt]
            ys += [v, v]
        out[key] = np.interp(t, np.array(xs), np.array(ys))
    return out


def f0_track(notes, syllables, b2t, n, seed=3):
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    starts_syll = {syl[4][0]: cons_dur(syl[1]) for syl in syllables}
    switch = []
    for j, (b, d, m) in enumerate(notes):
        ts = b2t(b) - (starts_syll.get(j, 0.0) + 0.01)
        switch.append((ts, m * 100.0))
    target = np.full(n, switch[0][1])
    for ts, c in switch:
        target[t >= ts] = c
    cents = second_order(target, 34.8, 0.5422)          # overshoot (Saitou)
    # preparation: small opposite dip before each change
    for k in range(1, len(switch)):
        dlt = switch[k][1] - switch[k - 1][1]
        if abs(dlt) > 1:
            amp = -np.sign(dlt) * min(22.0, abs(dlt) * 0.12)
            cents += amp * np.exp(-0.5 * ((t - (switch[k][0] - 0.05)) / 0.022) ** 2)
    # vibrato on long notes
    for j, (b, d, m) in enumerate(notes):
        t0, t1 = b2t(b), b2t(b + d)
        if t1 - t0 < 0.7:
            continue
        idx = (t >= t0) & (t < t1)
        tl = t[idx] - t0
        L = t1 - t0
        depth = 40.0 if j == len(notes) - 1 else 30.0
        ramp = np.clip((tl - 0.3) / 0.4, 0, 1) * np.clip((L - tl) / 0.08, 0, 1)
        rate = 5.6 + 0.6 * np.clip((tl - (L - 0.35)) / 0.35, 0, 1)
        ph = 2 * np.pi * np.cumsum(rate) / SR + rng.uniform(0, 2 * np.pi)
        cents[idx] += depth * ramp * np.sin(ph)
    # fine fluctuation (>10 Hz) + slow drift
    from scipy.signal import butter, sosfilt
    fine = sosfilt(butter(2, [10, 25], 'band', fs=SR, output='sos'), rng.standard_normal(n))
    fine *= 3.0 / (fine.std() + 1e-9)
    drift = sosfilt(butter(2, 1.0, 'low', fs=SR, output='sos'), rng.standard_normal(n))
    drift *= 4.0 / (drift.std() + 1e-9)
    cents += fine + drift
    return 440.0 * 2 ** ((cents / 100.0 - 69) / 12.0), target


def render_voice(syllables, notes, b2t, n, ah_scale=1.0, fric_gain=1.0, seed=11,
                 final_fade=1.4):
    segs = resolve_formants(build_segments(syllables, notes, b2t))
    tr = tracks_from_segments(segs, n)
    f0, target = f0_track(notes, syllables, b2t, n)
    # final decrescendo + breathier release on last note
    t = np.arange(n) / SR
    tend = b2t(notes[-1][0] + notes[-1][1])
    fade = np.clip((tend - t) / final_fade, 0, 1) ** 1.3
    fade[t < tend - final_fade] = 1.0
    tr['AV'] *= fade
    tr['AH'] *= np.where(t < tend, 0.6 + 0.4 * fade, 1.0)
    tr['OQ'] += (1 - fade) * 0.12 * (t < tend)
    tr['TILT'] += (1 - fade) * 0.2 * (t < tend)
    v, fr = synth_core(f0, tr['AV'], tr['AH'] * ah_scale, tr['AF'], tr['FF'], tr['FB'],
                       tr['OQ'], tr['TILT'], tr['F1'], tr['F2'], tr['F3'],
                       tr['B1'], tr['B2'], tr['B3'], 3500.0, 200.0, 4500.0, 300.0,
                       tr['FNZ'], seed)
    # frication is turbulence at a constriction: keep it out of the low band
    from scipy.signal import butter, sosfilt
    fr = sosfilt(butter(2, 1100, 'high', fs=SR, output='sos'), fr)
    return v + fric_gain * fr, v, fr, segs, tr, f0
