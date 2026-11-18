"""D15: voicing and pitch INSIDE voiceless consonants (p t k s sh f th hh), men vs ours vs CHIMERA on the fast bench:
per token, the voiced share of its frames (Praat) and the voiced frames' F0 re the next vowel's median (st).
    python3 d15_vl.py TAG"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, bench as BE
VL = ('p', 't', 'k', 's', 'sh', 'f', 'th', 'hh')
def toks(path, seg):
    s = parselmouth.Sound(path); P = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=600); out = []
    for i in range(len(seg) - 1):
        a, b, p = seg[i]
        if p not in VL or b - a < 0.02: continue
        ts = np.arange(a, b, 0.005); f = np.array([P.get_value_at_time(u) for u in ts])
        nx = [r for r in seg[i + 1:i + 3] if r[2] in HB.VOWELS]
        ref = np.nan
        if nx:
            c, d, _ = nx[0]; fv = np.array([P.get_value_at_time(u) for u in np.arange(c + 0.3 * (d - c), d - 0.3 * (d - c), 0.005)])
            ref = np.nanmedian(fv) if np.isfinite(fv).any() else np.nan
        v = np.isfinite(f)
        out.append(dict(p=p, voiced=float(v.mean()), hi=float(np.nanmax(12 * np.log2(f[v] / ref))) if v.any() and np.isfinite(ref) else np.nan))
    return out
tag = sys.argv[1]
for kind in ('man', 'ours', 'chimera'):
    R = []
    for name, idx in BE.FAST:
        if kind == 'chimera':
            import cx_probe as CX
            fn = os.path.join(HB.REN, 'cx', 'cx_%s_p%02d' % (name, idx)); S = json.load(open(fn + '.seg.json'))['segments']
            R += toks(fn + '.wav', [(a, b, CX.IPA2.get(i, i)) for a, b, i, k in S]); continue
        fn = os.path.join(HB.REN, 'hb_%s_p%02d_%s' % (name, idx, tag)); J = json.load(open(fn + '.json'))
        seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        R += toks(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (name, idx)) if kind == 'man' else fn + '.wav', seg)
    hi = np.array([r['hi'] for r in R]); hi = hi[np.isfinite(hi)]
    print('%-8s n %3d  voiced share inside voiceless consonants: median %.2f mean %.2f | highest F0 in them re next vowel: median %+.1f st, p90 %+.1f st, share > +3 st %.0f %%' %
          (kind, len(R), np.median([r['voiced'] for r in R]), np.mean([r['voiced'] for r in R]), np.median(hi), np.percentile(hi, 90), 100 * (hi > 3).mean()))
