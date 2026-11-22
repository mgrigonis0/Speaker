"""d38: the mean shape of a sung note change (NUS-48E sung). Each change V1 C V2 (>= 1.5 st, V1 >= 0.15 s, V2 >= 0.3 s,
voiced through a sonorant C) is normalised to share of the change (0 = V1 plateau, 1 = V2 plateau) and aligned on its 50 %
crossing; vibrato's phase is random across notes, so the MEAN shape keeps overshoot / preparation and averages vibrato out.
Prints the mean (and the across-token sd / sqrt n) every 20 ms from -200 to +400 ms; up vs down; small vs large intervals."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_bench as HB, refs as RF, parselmouth
V = set('aa ae ah ao aw ax ay eh er ey ih iy ow oy uh uw'.split()); SON = set('w y l r m n ng'.split())
T = np.arange(-0.15, 0.401, 0.005); tr = []
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(f)[:-4]; spk = name.split('_')[0]
    wav = os.path.join(HB.NUS_WAV, name + '.wav')
    if not os.path.exists(wav): continue
    sr, x = HB.read_wav(wav); lo, hi = (70, 500) if spk in RF.MEN_NUS else (120, 1000)
    p = parselmouth.Sound(x.astype(float), sr).to_pitch(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi)
    tt = p.xs(); f0 = p.selected_array['frequency']; seg = HB.labels(name)
    for i in range(1, len(seg) - 1):
        a1, b1, v1 = seg[i - 1]; ac, bc, c = seg[i]; a2, b2, v2 = seg[i + 1]
        if not (v1 in V and v2 in V and (c in SON or c in ('v','dh','z','zh','b','d','g')) and b1 - a1 >= 0.15 and b2 - a2 >= 0.3): continue
        m = (tt >= b1 - 0.35) & (tt <= min(b2, a2 + 0.5))
        if (f0[m] <= 0).mean() > 0.15: continue
        def pl(a, b):
            mm = (tt >= a) & (tt <= b) & (f0 > 0); return np.median(12 * np.log2(f0[mm])) if mm.sum() > 2 else None
        p1 = pl(b1 - 0.3 * (b1 - a1) - 0.15, b1 - 0.15); p2 = pl(a2 + 0.3 * (b2 - a2), a2 + 0.7 * (b2 - a2))
        if p1 is None or p2 is None or abs(p2 - p1) < 1.5: continue
        t_ = tt[m]; vv = f0[m] > 0; s = (12 * np.log2(np.interp(t_, t_[vv], f0[m][vv])) - p1) / (p2 - p1)
        k = np.where(np.convolve(s, np.ones(5) / 5, 'same') >= 0.5)[0]
        if not len(k): continue
        t50 = t_[k[0]]
        tr.append((p2 - p1, np.interp(T + t50, t_, s, left=np.nan, right=np.nan), (p2 - p1) * 100))
print(f'n = {len(tr)} sonorant note changes')
def show(sel, lab):
    X = np.array([t[1] for t in tr if sel(t)]); X = X[~np.isnan(X).any(1)]
    if len(X) < 8: return
    mu = X.mean(0); se = X.std(0) / np.sqrt(len(X))
    cents = np.median([abs(t[2]) for t in tr if sel(t)])
    print(f'{lab}: n {len(X)}, median interval {cents:.0f} c')
    print('   t(ms) ' + ' '.join(f'{int(round(1000*t)):5d}' for t in T[::4]))
    print('   share ' + ' '.join(f'{v:5.2f}' for v in mu[::4]))
    print('   se    ' + ' '.join(f'{v:5.2f}' for v in se[::4]))
    i10 = T[np.argmax(mu >= 0.1)]; i90 = T[np.argmax(mu >= 0.9)]
    post = mu[T > 0]; pre = mu[T < -0.02]
    print(f'   10-90 % {1000*(i90-i10):.0f} ms; peak after the change {100*(post.max()-1):.0f} % of the interval at {1000*T[T>0][post.argmax()]:.0f} ms; '
          f'dip before {100*(-pre.min()):.0f} % at {1000*T[T<-0.02][pre.argmin()]:.0f} ms')
show(lambda t: True, 'all')
show(lambda t: t[0] > 0, 'up')
show(lambda t: t[0] < 0, 'down')
show(lambda t: abs(t[0]) < 3.5, '<= 3 st')
show(lambda t: abs(t[0]) >= 3.5, '>= 4 st')
