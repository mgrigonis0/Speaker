"""S1 pass tests on the MRI vowels the singer uses (vt_model: Story 1996/2008 shapes, per-vowel session), with the
shared acoustic core (phys_tract.simulate) including the steady-flow friction and sqrt(f) wall-loss bands.
Replaces s1_tests.py for the current engine (that suite needs the old engine's fitted-shape cache).
Same criteria as research/notes/engine-architecture.md S1. Usage: python3 s1_suite_mri.py [losses 0|1]
Writes ../renders/s1_suite_mri[_nolossfix].json."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_tract as P
import vt_model as V

FIX = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0


def transfer(arr, k, rec='out', Ag=0.0, walls=True, n=1 << 16):
    src = np.zeros(n); src[0] = P.FS_INT
    wall = arr['wall'] if walls else np.zeros_like(arr['wall'])
    out, prec, urec = P.simulate(arr['A'], arr['dx'], wall, arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                                 arr['bt'], arr['bA'], arr['blen'], n, k['tract'][0], src, np.full(n, Ag), 8 * 980.0,
                                 k['tract'][len(k['tract']) // 2], k.get('lip_b', -1), P.VISC_EFF, P.FS_INT, FIX, FIX)
    x = {'out': out, 'p': prec}[rec]
    return np.fft.rfftfreq(n, 1 / P.FS_INT), 20 * np.log10(np.abs(np.fft.rfft(x)) + 1e-20)


def shape(v):
    A = V.vowel(v); return A, V.section_length(v) * len(A)


res = dict(loss_fixes=FIX)
# T2 closed lips: lowest resonance 150-200 Hz, BW 75-100 Hz (Fant 1972; Fujimura & Lindqvist 1971)
A, L = shape('aa')
arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False, lips_open=False)
f, H = transfer(arr, k, rec='p')
res['T2_closed_lips_aa'] = dict(peaks=P.peaks(f, H, 60, 1500, 2), target='lowest 150-200 Hz, BW 75-100 Hz')
# T3 closed-glottis bandwidths, all 2002 vowels (walls, losses, radiation, piriform), velum closed
T3 = {}
for v in V.VOWELS:
    A, L = shape(v)
    arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False)
    f, H = transfer(arr, k)
    T3[v] = P.peaks(f, H, 100, 5000, 5)
res['T3_closed_glottis'] = T3
b1 = [p[0][1] for p in T3.values()]; b2 = [p[1][1] for p in T3.values()]
res['T3_summary'] = dict(F1_bw_median=float(np.median(b1)), F1_bw_range=[float(min(b1)), float(max(b1))],
                         F2_bw_median=float(np.median(b2)), F2_bw_range=[float(min(b2)), float(max(b2))],
                         target='F1 35-90 Hz (~35 open/half-open, ~70 close vowels), F2 50-90 Hz')
# T4 open glottis on /a/: F1 up to ~13 % higher and wider (Birkholz 2019; Barney et al.)
T4 = {}
A, L = shape('aa')
for ag in (0.0, 0.05, 0.1, 0.2):
    arr, k = P.build_voice(A, L, sub=True, glottis=True, nose=False)
    f, H = transfer(arr, k, Ag=ag)
    T4[ag] = P.peaks(f, H, 100, 3000, 3)
res['T4_open_glottis_aa'] = T4
# T7 side branches on /a/: piriform zeros 4-5 kHz (Dang & Honda 1997)
T7 = {}
for lab, kw in (('none', dict(piriform=False)), ('piriform', dict(piriform=True))):
    arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False, **kw)
    f, H = transfer(arr, k)
    T7[lab] = dict(peaks=P.peaks(f, H, 2000, 6500, 6), dips=P.dips(f, H, 2000, 6500))
res['T7_side_branches_aa'] = T7
json.dump(res, open(os.path.join(HERE, '..', 'renders', f"s1_suite_mri{'' if FIX else '_nolossfix'}.json"), 'w'),
          indent=1, default=str)
print('losses fix', FIX)
print(' closed lips', res['T2_closed_lips_aa']['peaks'])
print(' F1 BW median/range', res['T3_summary']['F1_bw_median'], res['T3_summary']['F1_bw_range'],
      ' F2 BW', res['T3_summary']['F2_bw_median'], res['T3_summary']['F2_bw_range'])
for v, p in T3.items():
    print(f'  {v}: ' + '  '.join(f'{fr:.0f}/{bw:.0f}' for fr, bw, _ in p[:5]))
print(' open glottis /a/ F1:', {a: p[0] for a, p in T4.items()})
print(' piriform dips', T7['piriform']['dips'])
