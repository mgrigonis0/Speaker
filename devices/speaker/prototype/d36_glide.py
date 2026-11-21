"""d36: does the fold follow the tract? A held note through a y glide ("oo you", the soprano's "to you"): the folds get a
FIXED command (no ear, no pitch map: Q = note / F0_Q1, or Q given) and a fixed lung pressure; the tract moves u -> y -> u
(F1 646 -> 388 -> 646 Hz for her at E5 with the jaw tuning). Reports the F0 track against F1 and
  dev   the largest |F0 - F0 before the glide| during the glide, cents (a tissue-controlled fold: small)
  follow  the slope of ln F0 on ln F1 over the glide (1 = F0 rides F1: a lock; 0 = independent)
python3 d36_glide.py [midi] [Pl cmH2O,...] [Q-scale,...]   (env = body; V2_VOICE=1 for her)"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cfg, v2, lyrics as LY, score as SC, sv_fit
import d36_f1cross as D

midi = float(sys.argv[1]) if len(sys.argv) > 1 else 76
PLS = [float(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else [10.0, 15.0]
QSC = [float(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else [1.0]
word = os.environ.get('GLIDE_WORD', 'to you')
n = len(LY.default_notes(word))
art = SC.build(LY.parse(word, [(midi, 0.6)] * n), v2.CPS); cps = v2.CPS
A = np.asarray(art['aopen'], float); L = np.asarray(art['lens']); nf = len(L); N = int(nf / cps * v2.FS)
F1 = np.zeros(nf)
for k in range(nf):
    try: F1[k] = sv_fit.formants4(A[k], L[k])[0]
    except Exception: F1[k] = np.nan
gl = [(a, b) for k_, ph, a, b, p in art['events'] if ph in ('j', 'w', 'y', 'l', 'r')]
g0, g1 = (gl[-1][0] - 0.05, gl[-1][1] + 0.08) if gl else (0.9, 1.1)
hv = [(a, b) for k_, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
f0n = 440 * 2 ** ((midi - 69) / 12)
for pl in PLS:
    for qs in QSC:
        y, ug, ag = v2.synth(A, L, np.asarray(art['vp']), np.asarray(art['addu']), np.full(nf, f0n * qs), v2.lung(N, pl),
                             teeth=art['teeth'], holds=hv, releases=art.get('releases'))
        t, f = D.track(np.nan_to_num(np.asarray(y, float)), 44100)
        pre = f[(t > g0 - 0.12) & (t < g0) & (f > 0)]
        if len(pre) < 5: print('Pl %4.1f q %.2f: no voice before the glide' % (pl, qs)); continue
        fp = np.median(pre); s = (t >= g0) & (t <= g1) & (f > 0)
        c = 1200 * np.log2(f[s] / fp); dev = float(np.max(np.abs(c))) if s.any() else np.nan
        f1 = np.interp(t[s], np.arange(nf) / cps, F1)
        ok = np.isfinite(f1)
        fol = float(np.polyfit(np.log(f1[ok]), np.log(f[s][ok]), 1)[0]) if ok.sum() > 5 and np.ptp(np.log(f1[ok])) > 0.05 else np.nan
        vo = float(s.sum() * 0.005 / (g1 - g0))
        print('%s midi %d Pl %4.1f q %.2f: F0 before %4.0f (cmd %4.0f)  glide dev %4.0f c  follow %+.2f  voiced %.2f  F1 min %4.0f'
              % (os.environ.get('TAG', ''), midi, pl, qs, fp, f0n * qs, dev, fol, vo, np.nanmin(F1[int(g0 * cps):int(g1 * cps)])), flush=True)
