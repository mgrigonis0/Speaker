"""d38 research measure: where do sung note changes happen relative to the consonant between two vowels? (NUS-48E sung)
For V1 C V2 with a pitch change >= 1.5 st between V1's end plateau and V2's middle: the share of the change (log F0) done at
C start / C middle / V2 onset / V2 + 50 ms / + 100 ms (sonorant C only for the inside points); overshoot (cents past the
V2 target in the change's direction within 300 ms of V2 onset) and preparation (cents against the change in V1's last 150 ms)."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_bench as HB, refs as RF
import parselmouth
V = set('aa ae ah ao aw ax ay eh er ey ih iy ow oy uh uw'.split())
SON = set('w y l r m n ng'.split())
rows = []
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(f)[:-4]; spk = name.split('_')[0]
    wav = os.path.join(HB.NUS_WAV, name + '.wav')
    if not os.path.exists(wav): continue
    sr, x = HB.read_wav(wav)
    lo, hi = (70, 500) if spk in RF.MEN_NUS else (120, 1000)
    p = parselmouth.Sound(x.astype(float), sr).to_pitch(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi)
    tt = p.xs(); f0 = p.selected_array['frequency']
    def at(a, b):
        m = (tt >= a) & (tt <= b) & (f0 > 0)
        return np.log2(f0[m]) * 12 if m.sum() >= 2 else None
    seg = HB.labels(name)
    for i in range(1, len(seg) - 1):
        a1, b1, v1 = seg[i - 1]; ac, bc, c = seg[i]; a2, b2, v2 = seg[i + 1]
        if v1 not in V or v2 not in V or c in V or c in ('sil', 'sp'): continue
        if b1 - a1 < 0.15 or b2 - a2 < 0.25: continue
        s1 = at(b1 - 0.3 * (b1 - a1) - 0.15, b1 - 0.15)          # V1 plateau, before any preparation window
        s2 = at(a2 + 0.3 * (b2 - a2), a2 + 0.7 * (b2 - a2))
        if s1 is None or s2 is None: continue
        p1, p2 = np.median(s1), np.median(s2); d = p2 - p1
        if abs(d) < 1.5: continue
        sg = np.sign(d)
        def share(t):
            s = at(t - 0.01, t + 0.01)
            return None if s is None else float((np.median(s) - p1) / d)
        r = dict(c=c, son=c in SON, d=d, cs=share(ac), cm=share(0.5 * (ac + bc)), v0=share(a2 + 0.01),
                 v50=share(a2 + 0.05), v100=share(a2 + 0.10))
        o = at(a2, min(b2, a2 + 0.3)); r['over'] = None if o is None else float(100 * max(0.0, np.max(sg * (o - p2))))
        q = at(b1 - 0.15, b1); r['prep'] = None if q is None else float(100 * max(0.0, np.max(-sg * (q - p1))))
        r['cdur'] = bc - ac
        rows.append(r)
def med(k, sel):
    v = [r[k] for r in rows if sel(r) and r[k] is not None]
    return (np.median(v), np.percentile(v, 25), np.percentile(v, 75), len(v)) if v else (np.nan, np.nan, np.nan, 0)
print(f'note changes >= 1.5 st with V C V: n = {len(rows)}')
for lab, sel in (('sonorant C', lambda r: r['son']), ('obstruent C', lambda r: not r['son'])):
    print(lab)
    for k in ('cs', 'cm', 'v0', 'v50', 'v100'):
        m, a, b, n = med(k, sel); print(f'   share of the change done at {k:5s}: median {m:5.2f}  IQR {a:5.2f}..{b:5.2f}  n {n}')
    for k in ('over', 'prep'):
        m, a, b, n = med(k, sel); print(f'   {k:5s} cents: median {m:5.1f}  IQR {a:5.1f}..{b:5.1f}  n {n}')
