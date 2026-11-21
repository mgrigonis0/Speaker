"""d34: where do the folds stop following the pitch command? A held /a/ (the plan's mid-vowel area function of "ma"),
command F0 swept, lung pressure fixed: output F0 (Praat), the glottal area's swing (max - min over the last 0.2 s, cm^2:
0 = the folds do not oscillate) and its own frequency (zero crossings of the area's AC part).
python3 d34_folds.py [Pl cmH2O,...] [f0,...]   (V2_BODY etc. from the environment)"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cfg, v2, lyrics as LY, score as SC
art = SC.build(LY.parse(os.environ.get('WORD', 'ma'), [(57, 1.0)]), v2.CPS); A = np.asarray(art['aopen'], float); L = np.asarray(art['lens'])
k = int(0.6 * v2.CPS); a = A[k]; cps = v2.CPS; nf = int(0.7 * cps); N = int(nf / cps * v2.FS)
PL = [float(v) for v in sys.argv[1].split(',')] if len(sys.argv) > 1 else [8.0, 15.0, 25.0]
F0 = [float(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else [150, 250, 330, 400, 500, 650, 800]
for pl in PL:
    row = []
    for f in F0:
        y, ug, ag = v2.synth(np.repeat(a[None], nf, 0), np.full(nf, L[k]), np.zeros(nf), np.ones(nf), np.full(nf, f), np.full(N, pl * 980.0))
        y = np.nan_to_num(np.asarray(y, float)); s = y[int(0.4 * 44100):]
        P = parselmouth.Sound(s, 44100).to_pitch(time_step=0.005, pitch_floor=60, pitch_ceiling=1500).selected_array['frequency']
        fo = np.median(P[P > 0]) if (P > 0).any() else 0
        g = np.asarray(ag, float); ra = len(g) / (len(y) / 44100); g = g[int(0.5 * ra):]; sw = g.max() - g.min()
        gc = g - g.mean(); zc = np.sum((gc[:-1] < 0) & (gc[1:] >= 0)) / (len(g) / ra)
        row.append('%4.0f->%4.0f (sw %.3f, %4.0f Hz)' % (f, fo, sw, zc))
    print('%s Pl %4.1f: %s' % (os.environ.get('V2_BODY', 'male'), pl, ' | '.join(row)), flush=True)
