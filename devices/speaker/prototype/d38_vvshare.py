"""d38: how much of the vowel-to-vowel change (F2) is done when a consonant starts and when it releases (NUS-48E sung).
V1 C V2 with C a stop / nasal / fricative, |F2(V2) - F2(V1)| >= 300 Hz; F2 by Praat Burg (5 formants, ceiling 5000 men /
5500 women); plateau = median over 40-60 % of each vowel; edge values = median of the 20 ms next to the consonant."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_bench as HB, refs as RF, parselmouth
V = set('aa ae ah ao aw ax ay eh er ey ih iy ow oy uh uw'.split())
CL = {'b': 'stop', 'd': 'stop', 'g': 'stop', 'p': 'stop', 't': 'stop', 'k': 'stop', 'm': 'nasal', 'n': 'nasal',
      's': 'fric', 'z': 'fric', 'f': 'fric', 'v': 'fric', 'sh': 'fric'}
R = {}
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(f)[:-4]; spk = name.split('_')[0]
    wav = os.path.join(HB.NUS_WAV, name + '.wav')
    if not os.path.exists(wav): continue
    sr, x = HB.read_wav(wav)
    fm = parselmouth.Sound(x.astype(float), sr).to_formant_burg(time_step=0.005, max_number_of_formants=5,
                                                               maximum_formant=5000 if spk in RF.MEN_NUS else 5500)
    seg = HB.labels(name)
    def f2(a, b):
        v = [fm.get_value_at_time(2, t) for t in np.arange(a, b, 0.005)]
        v = [q for q in v if q == q]; return np.median(v) if len(v) >= 2 else None
    for i in range(1, len(seg) - 1):
        a1, b1, v1 = seg[i - 1]; ac, bc, c = seg[i]; a2, b2, v2 = seg[i + 1]
        if v1 not in V or v2 not in V or c not in CL or b1 - a1 < 0.12 or b2 - a2 < 0.12: continue
        P1 = f2(a1 + 0.4 * (b1 - a1), a1 + 0.6 * (b1 - a1)); P2 = f2(a2 + 0.4 * (b2 - a2), a2 + 0.6 * (b2 - a2))
        if P1 is None or P2 is None or abs(P2 - P1) < 300: continue
        E1 = f2(b1 - 0.02, b1); E2 = f2(a2, a2 + 0.02); E2b = f2(a2 + 0.04, a2 + 0.06)
        if None in (E1, E2, E2b): continue
        R.setdefault(CL[c], []).append(((E1 - P1) / (P2 - P1), (E2 - P1) / (P2 - P1), (E2b - P1) / (P2 - P1), bc - ac))
for k, v in R.items():
    A = np.array(v)
    print(f'{k:6s} n {len(A):4d}  C {1000*np.median(A[:,3]):.0f} ms | share of the V1->V2 F2 change: at C start {np.median(A[:,0]):5.2f} '
          f'(IQR {np.percentile(A[:,0],25):5.2f}..{np.percentile(A[:,0],75):5.2f}); at V2 onset {np.median(A[:,1]):5.2f} '
          f'(IQR {np.percentile(A[:,1],25):5.2f}..{np.percentile(A[:,1],75):5.2f}); V2 + 50 ms {np.median(A[:,2]):5.2f}')
