"""Anatomy audit: measure the tube engine's acoustics against published physiology.
Results -> ../renders/audit_tests.json (used by research/notes/anatomy-audit.md).

A. Formant bandwidths of every fitted vowel (male 43 sections / female 36), the engine as it is, then with each
   loss source switched off in turn (glottis closed, lips lossless, no per-section fade), to attribute them.
B. Lip-end reflection: ours (fixed -0.85, 5 kHz one-pole) vs a radiating piston (Flanagan / Beranek
   low-ka approximation) for real mouth openings.
C. Glottal-end reflection over one cycle from glottal aerodynamics, vs our fixed 0.75.
D. Closed-lips lowest resonance (walls): real tract ~150-200 Hz (Fant 1972; Fujimura & Lindqvist 1971).
E. Epilarynx/pharynx area ratio of every fitted shape (singer's formant needs >= ~6, Sundberg 1974) and the
   3 kHz envelope level with our epilarynx vs a narrowed one.
F. LF pulse open quotient for the presets' Rd.
"""
import os, sys, json, pickle
import numpy as np
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tube_engine import FS2, DX, EPI_CM, lf_params, n_sections, LIP_CUT
from tube_engine2 import sinus_spec, SINUS_REFL, constrict2
import tube_engine2 as T2

C = 35000.0; RHO = 0.00114


@njit(cache=True)
def impulse(A, nsteps, bj, blen, barea, glot, lip, fade, lipcut):
    """tube_engine2.impulse_response2 with the loss constants as arguments."""
    n = A.shape[0]
    R = np.zeros(n); L = np.zeros(n); jR = np.zeros(n + 1); jL = np.zeros(n + 1)
    mb = 1
    for b in range(blen.shape[0]):
        mb = max(mb, blen[b])
    bR = np.zeros((blen.shape[0], mb)); bL = np.zeros((blen.shape[0], mb)); bout = np.zeros(blen.shape[0])
    la = 1.0 - np.exp(-2.0 * np.pi * lipcut / FS2) if lipcut > 0 else 1.0
    lr = 0.0
    out = np.zeros(nsteps)
    for s in range(nsteps):
        src = 1.0 if s == 0 else 0.0
        jR[0] = L[0] * glot + src
        lr += la * (R[n - 1] - lr)
        jL[n] = lr * lip
        for i in range(1, n):
            if i == bj:
                S = A[i - 1] + A[i]
                sin = R[i - 1] + L[i]
                for b in range(blen.shape[0]):
                    S += barea[b]
                    sin += bL[b, 0]
                jL[i] = 2.0 * A[i - 1] / S * sin - R[i - 1]
                jR[i] = 2.0 * A[i] / S * sin - L[i]
                for b in range(blen.shape[0]):
                    bout[b] = 2.0 * barea[b] / S * sin - bL[b, 0]
            else:
                k = (A[i - 1] - A[i]) / (A[i - 1] + A[i] + 1e-12)
                w = k * (R[i - 1] + L[i])
                jR[i] = R[i - 1] - w
                jL[i] = L[i] + w
        for i in range(n):
            R[i] = jR[i] * fade
            L[i] = jL[i + 1] * fade
        for b in range(blen.shape[0]):
            m = blen[b]
            endv = bR[b, m - 1] * SINUS_REFL
            for q in range(m - 1, 0, -1):
                bR[b, q] = bR[b, q - 1] * fade
            bR[b, 0] = bout[b] * fade
            for q in range(0, m - 1):
                bL[b, q] = bL[b, q + 1] * fade
            bL[b, m - 1] = endv * fade
        out[s] = R[n - 1]
    return out


def peaks_bw(h, fmax=5000, n=4):
    """resonance peaks (Hz), -3 dB bandwidths (Hz) and peak level (dB re 0-Hz level)."""
    H = 20 * np.log10(np.abs(np.fft.rfft(h, 1 << 18)) + 1e-12)
    f = np.fft.rfftfreq(1 << 18, 1 / FS2)
    idx = np.nonzero((f > 60) & (f < fmax))[0]
    pk = [i for i in idx[1:-1] if H[i] > H[i - 1] and H[i] > H[i + 1]]
    out = []
    for i in pk[:n]:
        lev = H[i] - 3; l = i; r = i
        while l > 0 and H[l] > lev: l -= 1
        while r < len(H) - 1 and H[r] > lev: r += 1
        out.append((round(float(f[i])), round(float(f[r] - f[l])), round(float(H[i] - H[1]), 1)))
    return out


def run():
    res = {}
    cache = pickle.load(open(os.path.join(HERE, 'out', 'shape_cache2.pkl'), 'rb'))
    shapes = {(k[0], k[1]): v[0] for k, v in cache.items()}
    # ---- A. bandwidths
    conds = {'engine': (0.75, -0.85, 0.999, LIP_CUT), 'glottis closed': (1.0, -0.85, 0.999, LIP_CUT),
             'glottis closed + no fade': (1.0, -0.85, 1.0, LIP_CUT)}
    A_ = {}
    for (F, n), A in sorted(shapes.items(), key=lambda z: (z[0][1], z[0][0])):
        bj, blen, barea = sinus_spec(n)
        row = {}
        for cn, (g, l, fd, lc) in conds.items():
            h = impulse(A, 1 << 15, bj, blen, barea, g, l, fd, lc)
            row[cn] = peaks_bw(h)
        A_[f"{'male' if n == 43 else 'female'} {F}"] = row
    res['A_bandwidths'] = A_
    # ---- B. lip reflection: piston low-ka approx z = (ka)^2/2 + j*8ka/(3pi), r = (z-1)/(z+1)
    B = {}
    for area in (0.5, 2.0, 5.0):
        a = np.sqrt(area / np.pi)
        row = {}
        for f in (250, 500, 1000, 2000, 4000):
            ka = 2 * np.pi * f / C * a
            z = ka ** 2 / 2 + 1j * 8 * ka / (3 * np.pi)
            r = (z - 1) / (z + 1)
            ours = 0.85 / np.sqrt(1 + (f / LIP_CUT) ** 2)
            row[f] = dict(piston_abs_r=round(float(abs(r)), 3), ours_abs_r=round(float(ours), 3))
        B[f'{area} cm2'] = row
    res['B_lip_reflection'] = B
    # ---- C. glottal reflection over a cycle (male modal: Ps 8 cmH2O, peak glottal area 0.15 cm2, epilarynx 1.2 cm2)
    Ps = 8 * 980.0
    v = np.sqrt(2 * Ps / RHO)
    Cc = {}
    for Aepi in (1.2, 0.5):
        Zt = RHO * C / Aepi
        row = {}
        for Ag in (0.0, 0.02, 0.05, 0.1, 0.15, 0.2):
            if Ag == 0:
                r = 1.0
            else:
                Zg = RHO * v / Ag                                   # differential kinetic resistance dP/dU
                r = (Zg - Zt) / (Zg + Zt)
            row[Ag] = round(float(r), 3)
        Cc[f'epilarynx {Aepi} cm2'] = row
    res['C_glottal_reflection'] = dict(ps_cmH2O=8, v_cm_s=round(float(v)), by_glottal_area_cm2=Cc)
    # ---- D. closed lips
    D = {}
    for (F, n), A in shapes.items():
        if F not in ((640, 1190, 2390), (749, 1392, 2772)):
            continue
        bj, blen, barea = sinus_spec(n)
        Ac, _ = constrict2(A, 'labial', 0.001)
        Ac[-2:] = 0.001
        h = impulse(Ac, 1 << 15, bj, blen, barea, 0.75, -0.85, 0.999, LIP_CUT)
        D[f"{'male' if n == 43 else 'female'} AH closed lips"] = peaks_bw(h, 3000, 2)
    res['D_closed_lips_lowest_resonances'] = D
    # ---- E. epilarynx / lower-pharynx area ratio and 3 kHz level
    E = {}
    for (F, n), A in shapes.items():
        e = max(2, int(round(EPI_CM / DX)))
        low_ph = float(np.max(A[e:e + int(round(3.0 / DX))]))
        E[f"{'male' if n == 43 else 'female'} {F}"] = round(low_ph / A[0], 2)
    res['E_pharynx_over_epilarynx_ratio'] = E
    E2 = {}
    for (F, n), A in shapes.items():
        if F != (640, 1190, 2390):
            continue
        bj, blen, barea = sinus_spec(n)
        for epi in (1.2, 0.5, 0.35):
            Ae = A.copy(); e = max(2, int(round(EPI_CM / DX))); Ae[:e] = epi
            h = impulse(Ae, 1 << 15, bj, blen, barea, 0.75, -0.85, 0.999, LIP_CUT)
            Hh = 20 * np.log10(np.abs(np.fft.rfft(h, 1 << 16)) + 1e-12); f = np.fft.rfftfreq(1 << 16, 1 / FS2)
            L1 = Hh[(f > 400) & (f < 900)].max(); L3 = Hh[(f > 2300) & (f < 3500)].max()
            E2[f'epilarynx {epi} cm2 (ratio {round(3.0 / epi, 1)})'] = dict(peaks=peaks_bw(h, 4500, 6),
                                                                           L_2300_3500_minus_L1_db=round(float(L3 - L1), 1))
    res['E_singers_formant_test_male_AH'] = E2
    # ---- F. LF open quotient
    Fq = {}
    for rd in (0.6, 0.8, 1.0, 1.4, 2.0, 2.7):
        alpha, E0, eps, shift, Delta, Te, omega = lf_params(rd)
        Ta = -0.01 + 0.048 * rd
        Fq[rd] = dict(Te=round(float(Te), 3), Oq_approx=round(float(min(1.0, Te + 2 * Ta)), 3))
    res['F_lf_open_quotient'] = Fq
    return res


if __name__ == '__main__':
    r = run()
    json.dump(r, open(os.path.join(HERE, '..', 'renders', 'audit_tests.json'), 'w'), indent=1, default=str)
    print(json.dumps({k: v for k, v in r.items() if k != 'A_bandwidths'}, indent=1, default=str))
    for k, v in r['A_bandwidths'].items():
        print(k); [print('   ', c, x) for c, x in v.items()]
