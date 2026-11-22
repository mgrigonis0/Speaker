"""d38: the sung note change in time, sonorant C between vowels (NUS-48E): 10 / 50 / 90 % of the change, in ms from the
consonant's start and as a share of the consonant; the 10-90 % duration."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_bench as HB, refs as RF, parselmouth
V = set('aa ae ah ao aw ax ay eh er ey ih iy ow oy uh uw'.split()); SON = set('w y l r m n ng'.split())
out = []
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(f)[:-4]; spk = name.split('_')[0]
    wav = os.path.join(HB.NUS_WAV, name + '.wav')
    if not os.path.exists(wav): continue
    sr, x = HB.read_wav(wav); lo, hi = (70, 500) if spk in RF.MEN_NUS else (120, 1000)
    p = parselmouth.Sound(x.astype(float), sr).to_pitch(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi)
    tt = p.xs(); f0 = p.selected_array['frequency']
    seg = HB.labels(name)
    for i in range(1, len(seg) - 1):
        a1, b1, v1 = seg[i - 1]; ac, bc, c = seg[i]; a2, b2, v2 = seg[i + 1]
        if v1 not in V or v2 not in V or c not in SON or b1 - a1 < 0.15 or b2 - a2 < 0.25: continue
        m = (tt >= b1 - 0.15) & (tt <= a2 + 0.2)
        if (f0[m] <= 0).mean() > 0.1: continue
        def pl(a, b):
            mm = (tt >= a) & (tt <= b) & (f0 > 0); return np.median(12 * np.log2(f0[mm])) if mm.sum() > 2 else None
        p1 = pl(b1 - 0.3 * (b1 - a1) - 0.15, b1 - 0.15); p2 = pl(a2 + 0.3 * (b2 - a2), a2 + 0.7 * (b2 - a2))
        if p1 is None or p2 is None or abs(p2 - p1) < 1.5: continue
        t_ = tt[m]; s = (12 * np.log2(np.maximum(f0[m], 1)) - p1) / (p2 - p1)
        s = np.convolve(s, np.ones(5) / 5, mode='same')          # 25 ms smoothing against jitter
        def cross(q):
            k = np.where(s >= q)[0]; return t_[k[0]] if len(k) else None
        c10, c50, c90 = cross(0.1), cross(0.5), cross(0.9)
        if None in (c10, c50, c90): continue
        out.append((c, bc - ac, c10 - ac, c50 - ac, c90 - ac, c90 - c10, (c50 - ac) / (bc - ac)))
A = np.array([o[1:] for o in out])
print(f'n = {len(A)} sonorant V C V note changes >= 1.5 st')
for j, k in enumerate(['C duration', '10% from C start', '50% from C start', '90% from C start', '10-90% duration', '50% as share of C']):
    u = 1 if j == 5 else 1000
    print(f'  {k:20s} median {u*np.median(A[:,j]):7.2f}  IQR {u*np.percentile(A[:,j],25):7.2f} .. {u*np.percentile(A[:,j],75):7.2f}')
