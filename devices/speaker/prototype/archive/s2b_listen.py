"""S2b preview: body-cover folds under CT/TA/LCA motor-unit pools (neural ripple), MRI /a/ tract
(Story et al. 1996), triangular glottis, lungs. Swell shape from the VocalSet references (~4 dB, peak ~70 % into the note).
Writes ../renders/s2b_preview.wav (+ a no-ripple control s2b_preview_steady.wav for A/B)."""
import os, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_glottis as G
import mu_pool as M
FS = G.FS_INT; CD = 16; FC = FS // CD
arr, keys = G.build(G.STORY96_AA, G.STORY96_LEN)
notes = [(0.15, 1.6), (0.25, 1.6), (0.05, 2.4)]          # CT activation target, seconds
X0 = (0.04, 0.03)                                          # vocal-process half-widths (cm), triangular glottis
P0 = 7.0; alpha = np.log(0.5) / np.log(0.7)                # swell bump peaks at 70 % of the note


def envelopes():
    Pl, act = [], []
    for k, (a, d) in enumerate(notes):
        n = int(d * FS); u = np.arange(n) / n
        p = P0 * (0.85 + 0.30 * np.sin(np.pi * u ** alpha) ** 2)
        r = int(0.06 * FS); w = 0.5 - 0.5 * np.cos(np.pi * np.arange(r) / r)
        p[:r] *= (0.3 + 0.7 * w) if k else w                                   # onset (from silence for the first)
        p[-r:] *= (0.3 + 0.7 * w[::-1]) if k < len(notes) - 1 else w[::-1]     # legato dip / final release
        Pl.append(p); act.append(np.full(n, a))
    Pl = np.concatenate(Pl) * G.CMH2O; act = np.concatenate(act)
    k = int(0.04 * FS); act = np.convolve(np.pad(act, k, mode='edge'), np.ones(k) / k, 'same')[k:-k]
    return Pl, act


def render(ripple, name, seed=3):
    Pl, act = envelopes(); n = len(Pl)
    c = lambda x: x[::CD][: n // CD + 1]
    tg = dict(CT=c(act), TA=np.full(len(c(act)), 0.2), LCA=np.full(len(c(act)), 0.5))
    if ripple:
        tg = M.activations(tg, FC, seed)
    out, Ug, Ag, Ps, x1, x2 = G.run_bcm(arr, keys, n / FS, Pl, act=tg['CT'], ata=tg['TA'], alc=tg['LCA'], cdec=CD, x0=X0, tri=1.0)
    y = G.to44(out); y = y / np.max(np.abs(y)) * 0.8
    w = wave.open(os.path.join(HERE, '..', 'renders', name), 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
    return y


if __name__ == '__main__':
    render(True, 's2b_preview.wav'); render(False, 's2b_preview_steady.wav')
    print('ok')
