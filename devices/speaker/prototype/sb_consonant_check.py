"""Stage B(a)2: Story 2005 consonant shapes (Tables I, II) through our acoustic network (closed glottis, impulse at
the glottis, radiation from lips + nostrils), against published targets:
  nasals m / n / ng: murmur formant N1 250-300 Hz (Fujimura 1962, as cited by Pruthi & Espy-Wilson 2004 and in
     Baltistica); antiresonance Z1 m 750-1250, n 1450-2200, ng > 3000 Hz (Fujimura 1962 as cited in teaching
     material: indicative only, primary not read)
  /r/: F3 1300-1800 Hz (Espy-Wilson & Narayanan, ASA 1997 abstract), ~1600 Hz (Boyce & Espy-Wilson 1997),
     prevocalic < 2000 Hz
  /l/: F3 ~2500 Hz (Espy-Wilson 1992 as cited), F3 - F2 > 3.5 Bark
Closures (a_c = 0) are represented by A_CLOSED in the network (the 1D solver needs A > 0).
Nasal port area: Story's Table I a_np (1.04 / 1.09 / 1.26 cm^2) and his VCV demo maximum 0.1 cm^2 (the paper does not
reconcile the two): both reported.
Usage (from prototype/): python3 sb_consonant_check.py"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import phys_tract as P, story_vt as SV

N = 1 << 17
A_CLOSED = 0.01      # cm^2 (1e-3 made the lip radiation terms unstable: NaN)


def tf(Au, tot, vp=0.0, lips_open=True):
    arr, k = P.build_voice(np.maximum(Au, A_CLOSED), tot, sub=False, glottis=False, nose=vp > 0, vp_area=vp, lips_open=lips_open)
    src = np.zeros(N); src[0] = P.FS_INT
    out = P.simulate(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                     arr['bt'], arr['bA'], arr['blen'], N, k['tract'][0], src, np.zeros(N), 8 * 980.0,
                     k['tract'][len(k['tract']) // 2], k.get('lip_b', -1), getattr(P, 'VISC_EFF', P.VISC_F), P.FS_INT, 1.0, 1.0)[0]
    f = np.fft.rfftfreq(N, 1 / P.FS_INT); H = 20 * np.log10(np.abs(np.fft.rfft(out)) + 1e-20)
    return f, H


def bark(f):
    return 13 * np.arctan(0.00076 * f) + 3.5 * np.arctan((f / 7500.0) ** 2)


R = {}
for c in ('m', 'n', 'ng'):
    q1, q2, lc, ac, rc, sc, mc, anp = SV.CONS[c]
    A, L = SV.area_function(q1, q2, cons=[(lc, ac, rc, sc, mc)]); Au, tot = SV.to_uniform(A, L)
    for vp in (anp, 0.1):
        f, H = tf(Au, tot, vp, lips_open=(c != 'm'))        # closed lips do not radiate
        pk = P.peaks(f, H, 100, 4000, 4); dp = P.dips(f, H, 400, 5000)
        R[f'{c}_vp{vp}'] = dict(peaks=[(round(a), round(b)) for a, b, *_ in pk], dips=[round(x) for x in dp][:4],
                                closed_sections=int(np.sum(A < 0.01)))
        print(c, 'vp', vp, 'N1..', R[f'{c}_vp{vp}']['peaks'], 'zeros', R[f'{c}_vp{vp}']['dips'], 'closed sections', R[f'{c}_vp{vp}']['closed_sections'], flush=True)
for tab, nm in ((SV.LIQ, 'best'), (SV.LIQ_TUNED, 'tuned')):
    for c in ('r', 'l'):
        q1, q2, lcs, acs, rcs, scs, mcs = tab[c]
        A, L = SV.area_function(q1, q2, cons=list(zip(lcs, acs, rcs, scs, mcs))); Au, tot = SV.to_uniform(A, L)
        f, H = tf(Au, tot)
        F = [p[0] for p in P.peaks(f, H, 100, 4000, 3)]
        R[f'{c}_{nm}'] = dict(F=[round(x) for x in F], F3_minus_F2_bark=round(float(bark(F[2]) - bark(F[1])), 2) if len(F) > 2 else None)
        print(c, nm, 'F1-F3', R[f'{c}_{nm}']['F'], 'F3-F2 (Bark)', R[f'{c}_{nm}']['F3_minus_F2_bark'], flush=True)
for c in ('b', 'd', 'g'):
    q1, q2, lc, ac, rc, sc, mc, anp = SV.CONS[c]
    A, L = SV.area_function(q1, q2, cons=[(lc, ac, rc, sc, mc)])
    R[c] = dict(closed_sections=int(np.sum(A < 0.01)), min_area=round(float(A.min()), 4))
    print(c, 'closed sections', R[c]['closed_sections'], 'min area', R[c]['min_area'])
json.dump(R, open('../renders/sb_consonant_check.json', 'w'), indent=1)
