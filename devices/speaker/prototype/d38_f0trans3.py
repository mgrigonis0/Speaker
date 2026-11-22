"""d38: per-consonant pitch-change timing for single sonorants (w, l, r, m/n, y) and for two-sonorant clusters across a note
change (V C1 C2 V, both sonorants: where the 50 % point falls relative to the C1|C2 boundary). NUS-48E sung."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_bench as HB, refs as RF, parselmouth
V = set('aa ae ah ao aw ax ay eh er ey ih iy ow oy uh uw'.split()); SON = set('w y l r m n ng'.split())
one = {}; two = []
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(f)[:-4]; spk = name.split('_')[0]
    wav = os.path.join(HB.NUS_WAV, name + '.wav')
    if not os.path.exists(wav): continue
    sr, x = HB.read_wav(wav); lo, hi = (70, 500) if spk in RF.MEN_NUS else (120, 1000)
    p = parselmouth.Sound(x.astype(float), sr).to_pitch(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi)
    tt = p.xs(); f0 = p.selected_array['frequency']; seg = HB.labels(name)
    def pl(a, b):
        mm = (tt >= a) & (tt <= b) & (f0 > 0); return np.median(12 * np.log2(f0[mm])) if mm.sum() > 2 else None
    def half(a1, b1, a2, b2, t0, t1):
        p1 = pl(b1 - 0.3 * (b1 - a1) - 0.15, b1 - 0.15); p2 = pl(a2 + 0.3 * (b2 - a2), a2 + 0.7 * (b2 - a2))
        if p1 is None or p2 is None or abs(p2 - p1) < 1.5: return None
        m = (tt >= t0) & (tt <= t1)
        if (f0[m] <= 0).mean() > 0.1: return None
        s = np.convolve((12 * np.log2(np.maximum(f0[m], 1)) - p1) / (p2 - p1), np.ones(5) / 5, mode='same')
        k = np.where(s >= 0.5)[0]; return tt[m][k[0]] if len(k) else None
    for i in range(1, len(seg) - 1):
        a1, b1, v1 = seg[i - 1]; ac, bc, c = seg[i]; a2, b2, v2 = seg[i + 1]
        if v1 in V and v2 in V and c in SON and b1 - a1 >= 0.15 and b2 - a2 >= 0.25:
            h = half(a1, b1, a2, b2, b1 - 0.15, a2 + 0.2)
            if h is not None:
                one.setdefault({'m': 'n', 'ng': 'n'}.get(c, c), []).append((h - ac) / (bc - ac))
    for i in range(1, len(seg) - 2):
        a1, b1, v1 = seg[i - 1]; aa, ba, c1 = seg[i]; ab, bb, c2 = seg[i + 1]; a2, b2, v2 = seg[i + 2]
        if v1 in V and v2 in V and c1 in SON and c2 in SON and b1 - a1 >= 0.15 and b2 - a2 >= 0.25:
            h = half(a1, b1, a2, b2, b1 - 0.15, a2 + 0.2)
            if h is not None: two.append((c1 + c2, (h - ba) * 1000, ba - aa, bb - ab))
for c, v in sorted(one.items()):
    print(f'{c:3s} n {len(v):3d}  50 % of the change at share {np.median(v):5.2f} of the consonant (IQR {np.percentile(v,25):5.2f}..{np.percentile(v,75):5.2f})')
if two:
    d = np.array([t[1] for t in two])
    print(f'two-sonorant clusters n {len(two)}: 50 % point {np.median(d):.0f} ms from the C1|C2 boundary (IQR {np.percentile(d,25):.0f}..{np.percentile(d,75):.0f}; <0 = inside C1)')
    for t in two[:25]: print('   ', t[0], f'{t[1]:6.0f} ms', f'C1 {1000*t[2]:.0f} C2 {1000*t[3]:.0f}')
