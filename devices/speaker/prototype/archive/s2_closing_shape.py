"""S2u: closing-phase shape of the glottal flow vs loudness (layered cover, CT 0.3, singer TA schedule).

Per cycle, on the flow an inverse-filtering study would see (zero-phase 4th-order low-pass; 1.1 kHz like a
Rothenberg mask, and 4 kHz like a microphone inverse filter), measures:
  AC flow (mL/s), MFDR (L/s^2), NAQ = AC / (MFDR * T) (Alku et al. 2002), ClQ = closing time / T
  (flow peak -> flow minimum), OQ (flow above min + 10 % AC), SQ = opening / closing time,
and on the unfiltered model flow the "cut" at closure:
  U_cut = flow still moving when the glottal area first reaches zero (as a fraction of AC), and
  the share of the flow drop that happens in the last 10 % of the closing time.
Usage (from prototype/): python3 s2_closing_shape.py
"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
from scipy.signal import butter, sosfiltfilt
import s2_suite as T, phys_glottis as G, singer as S

FS = T.FS
PS = (4.0, 5.7, 7.0, 10.0)


def lp(x, fc):
    return sosfiltfilt(butter(4, fc, fs=FS, output='sos'), x)


def cycles(u):
    """cycle boundaries = flow minima, one per period (period from autocorrelation)"""
    x = u - u.mean(); n = len(x)
    ac = np.correlate(x[:min(n, 40000)], x[:min(n, 40000)], 'full')[min(n, 40000) - 1:]
    lo = int(FS / 600); T0 = lo + int(np.argmax(ac[lo:int(FS / 60)]))
    b = []; i = int(np.argmin(u[:T0]))
    while i + T0 + T0 // 2 < n:
        j0 = i + int(0.7 * T0); j1 = i + int(1.3 * T0)
        i = j0 + int(np.argmin(u[j0:j1])); b.append(i)
    return np.array(b), T0


def per_cycle(u, b):
    rows = []
    for a, c in zip(b[:-1], b[1:]):
        seg = u[a:c + 1]; Tn = (c - a) / FS
        acf = seg.max() - seg.min(); ip = int(np.argmax(seg))
        du = np.diff(seg) * FS; mfdr = -du.min()
        # closing: peak -> first point within 2 % AC of the end minimum
        tail = seg[ip:]; ic = ip + int(np.argmax(tail <= seg.min() + 0.02 * acf))
        # opening: start minimum -> peak, from the last point within 2 % AC of the minimum
        head = seg[:ip + 1]; io = int(np.where(head <= seg.min() + 0.02 * acf)[0][-1])
        rows.append(dict(T=Tn, ac=acf, mfdr=mfdr, naq=acf / (mfdr * Tn), clq=(ic - ip) / FS / Tn,
                         oq=float(np.mean(seg > seg.min() + 0.1 * acf)),
                         sq=(ip - io) / max(ic - ip, 1)))
    return {k: float(np.median([r[k] for r in rows])) for k in rows[0]}


def cut(Ug, Ag, b):
    """at the instant the glottal area reaches its cycle minimum (full or partial closure; the layered cover
    often closes only locally): flow still above the cycle minimum (fraction of AC) and the flow's falling
    slope there (fraction of MFDR). Large values = the area stops the flow while it is still moving fast."""
    fr = []; sl = []
    for a, c in zip(b[:-1], b[1:]):
        seg = Ug[a:c + 1]; ar = Ag[a:c + 1]; acf = seg.max() - seg.min()
        ip = int(np.argmax(seg)); iz = ip + int(np.argmin(ar[ip:]))
        if acf <= 0 or iz <= ip + 1: continue
        du = np.diff(seg) * FS; mfdr = -du.min()
        fr.append((seg[iz] - seg.min()) / acf)
        sl.append(-du[min(iz - 1, len(du) - 1)] / mfdr)
    return float(np.median(fr)), float(np.median(sl))


def main():
    out = {}
    for P in PS:
        n = int(0.8 * FS); ta = float(S.ta_of(P))
        (y, Ug, Ag, Ps, c1, c2), ach = T.sim(P * G.CMH2O * T.ramp(n), 0.3, dict(LCA=0.5, IA=0.5, PCA=0.0, TA=ta))
        s = int(0.35 * FS)
        ys = G.to44(y[s:]); lev = 10 * np.log10(np.mean(ys ** 2))
        ug = Ug[s:]; ag = Ag[s:]
        r = {'P_cmH2O': P, 'TA': round(ta, 3), 'level_dB': round(lev, 1), 'mean_flow': round(float(ug.mean()), 1)}
        b, T0 = cycles(lp(ug, 1100.0))
        r['F0'] = round(FS / T0, 1)
        for fc in (1100.0, 4000.0):
            m = per_cycle(lp(ug, fc), b)
            r[f'lp{int(fc)}'] = dict(ac=round(m['ac'], 1), mfdr_Ls2=round(m['mfdr'] / 1000, 0), naq=round(m['naq'], 3),
                                     clq=round(m['clq'], 3), oq=round(m['oq'], 2), sq=round(m['sq'], 2))
        bu, _ = cycles(ug)
        fc_, slp = cut(ug, ag, bu)
        r['flow_at_area_min_frac_AC'] = round(fc_, 3); r['slope_at_area_min_frac_MFDR'] = round(slp, 3)
        r['min_area_cm2'] = round(float(ag.min()), 4); r['chink_cm2'] = round(float(np.mean(ach)), 4)
        r['mfdr_4k_over_1k'] = round(r['lp4000']['mfdr_Ls2'] / r['lp1100']['mfdr_Ls2'], 2)
        out[str(P)] = r
        print(json.dumps(r), flush=True)
    lv = np.array([out[str(P)]['level_dB'] for P in PS])
    for key in ('naq', 'clq', 'mfdr_Ls2', 'ac'):
        v = np.array([out[str(P)]['lp4000'][key] for P in PS])
        y = np.log10(v) if key in ('mfdr_Ls2', 'ac') else v
        sl = np.polyfit(lv, y, 1)[0]
        print(f'{key:9s} vs level: slope {sl:+.4f} per dB' + (' (log10)' if key in ('mfdr_Ls2', 'ac') else ''))
    json.dump(out, open('../renders/s2u_closing_shape.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
