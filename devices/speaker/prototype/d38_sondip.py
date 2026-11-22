"""d38: F0 and level of sung sonorants between two vowels on the SAME note (|change| < 0.5 st), NUS-48E sung: F0 at the
consonant's middle re the vowels' (cents), and the 300-3000 Hz level re the following vowel (dB)."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_bench as HB, refs as RF, parselmouth
from scipy.signal import butter, sosfiltfilt
V = set('aa ae ah ao aw ax ay eh er ey ih iy ow oy uh uw'.split()); SON = {'w': 'w', 'y': 'y', 'l': 'l', 'r': 'r', 'm': 'nas', 'n': 'nas'}
R = {}
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(f)[:-4]; spk = name.split('_')[0]
    wav = os.path.join(HB.NUS_WAV, name + '.wav')
    if not os.path.exists(wav): continue
    sr, x = HB.read_wav(wav); lo, hi = (70, 500) if spk in RF.MEN_NUS else (120, 1000)
    p = parselmouth.Sound(x.astype(float), sr).to_pitch(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi)
    tt = p.xs(); f0 = p.selected_array['frequency']
    band = sosfiltfilt(butter(4, [300, 3000], 'bandpass', fs=sr, output='sos'), x)
    def lev(a, b):
        s = band[int(a * sr):int(b * sr)]; return 10 * np.log10(np.mean(s ** 2) + 1e-20)
    def pl(a, b):
        m = (tt >= a) & (tt <= b) & (f0 > 0); return np.median(1200 * np.log2(f0[m])) if m.sum() > 2 else None
    seg = HB.labels(name)
    for i in range(1, len(seg) - 1):
        a1, b1, v1 = seg[i - 1]; ac, bc, c = seg[i]; a2, b2, v2 = seg[i + 1]
        if v1 not in V or v2 not in V or c not in SON or b1 - a1 < 0.12 or b2 - a2 < 0.15 or bc - ac < 0.05: continue
        e1 = pl(b1 - 0.06, b1 - 0.01); e2 = pl(a2 + 0.01, a2 + 0.06); m = pl(ac + 0.4 * (bc - ac), ac + 0.6 * (bc - ac))
        if None in (e1, e2, m) or abs(e2 - e1) > 50: continue
        R.setdefault(SON[c], []).append((m - 0.5 * (e1 + e2), lev(ac + 0.3 * (bc - ac), ac + 0.7 * (bc - ac)) - lev(a2 + 0.3 * (b2 - a2), a2 + 0.7 * (b2 - a2))))
for k, v in sorted(R.items()):
    A = np.array(v)
    print(f'{k:3s} n {len(A):3d}  F0 at the middle re the vowels: {np.median(A[:,0]):6.1f} c (IQR {np.percentile(A[:,0],25):.0f}..{np.percentile(A[:,0],75):.0f});'
          f'  level re next vowel {np.median(A[:,1]):5.1f} dB (IQR {np.percentile(A[:,1],25):.1f}..{np.percentile(A[:,1],75):.1f})')
