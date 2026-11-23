"""d39: is the sung h voiced? Share of each NUS h's 5 ms frames with a pitch (Praat cc, 75-1000 Hz), and its HNR, by context
(after a vowel / sonorant, after silence). Also p t k aspiration for comparison. -> research/runs/d39/hvoice.txt"""
import os, glob, numpy as np, parselmouth
from scipy.io import wavfile
D = '/home/claude/data'; OUT = os.path.join(os.path.dirname(__file__), '..', 'research', 'runs', 'd39', 'hvoice.txt')
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split()); SON = V | set('m n ng l r w y'.split())
res = {'h after voiced': [], 'h after sil': [], 'h other': []}
for lab in sorted(glob.glob(D + '/nus/*_sing_*.txt')):
    wavp = D + '/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'
    P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
    idx = [i for i in range(1, len(P) - 1) if P[i][2] == 'hh' and P[i + 1][2] in V]
    if not idx: continue
    fs, x = wavfile.read(wavp); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
    snd = parselmouth.Sound(x / (np.abs(x).max() + 1e-9), fs)
    pt = snd.to_pitch_cc(time_step=0.005, pitch_floor=75, pitch_ceiling=1000)
    ts = pt.xs(); f = pt.selected_array['frequency']
    for i in idx:
        a, b, _ = P[i]; m = (ts >= a + 0.005) & (ts <= b - 0.005)
        if m.sum() < 3: continue
        k = 'h after voiced' if P[i - 1][2] in SON else ('h after sil' if P[i - 1][2] in ('sil', 'sp') else 'h other')
        res[k].append(np.mean(f[m] > 0))
with open(OUT, 'w') as fo:
    for k, v in res.items():
        if v: v = np.array(v); fo.write('%-15s n %3d  voiced share median %.2f  IQR %.2f-%.2f  share of h >= 80%% voiced %.2f  fully voiceless (<20%%) %.2f\n' % (k, len(v), np.median(v), *np.percentile(v, [25, 75]), np.mean(v >= .8), np.mean(v < .2)))
print(open(OUT).read())
