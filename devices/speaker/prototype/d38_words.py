"""d38: real singers' "word(s)" (GTSinger sung): w length, w level re the vowel (dB, 300-3000 Hz), and where the pitch
moves relative to the w when the previous note differs (>= 1 st)."""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refs as RF, parselmouth
from scipy.signal import butter, sosfiltfilt
I = json.load(open(RF.INDEX)); rows = []
for t in [t for k in ('words', 'word') for t in I[k] if t['mode'] == 'sung']:
    ph = t['phones']
    if ph[0][2] != 'w' or len(ph) < 2 or ph[1][2] != 'er': continue
    x, sr, t0 = RF.load(t, pad=0.45)
    (wa, wb, _), (va, vb, _) = ph[0], ph[1]
    band = sosfiltfilt(butter(4, [300, 3000], 'bandpass', fs=sr, output='sos'), x)
    def lev(a, b):
        s = band[int((a - t0) * sr):int((b - t0) * sr)]; return 10 * np.log10(np.mean(s ** 2) + 1e-20) if len(s) > 10 else np.nan
    wl = lev(wa + 0.3 * (wb - wa), wa + 0.7 * (wb - wa)) - lev(va + 0.3 * (vb - va), va + 0.7 * (vb - va))
    p = parselmouth.Sound(x, sr).to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=1000)
    tt = p.xs() + t0; f0 = p.selected_array['frequency']
    def pl(a, b):
        m = (tt >= a) & (tt <= b) & (f0 > 0); return np.median(12 * np.log2(f0[m])) if m.sum() > 3 else None
    prev = pl(wa - 0.35, wa - 0.12); vow = pl(va + 0.3 * (vb - va), va + 0.7 * (vb - va))
    share = None
    if prev is not None and vow is not None and abs(vow - prev) >= 1.0:
        mid = pl(wa + 0.4 * (wb - wa), wa + 0.6 * (wb - wa))
        share = None if mid is None else (mid - prev) / (vow - prev)
    rows.append((t['speaker'], wb - wa, wl, share))
A = np.array([(r[1], r[2]) for r in rows])
print(f'n {len(rows)} sung "word(s)" (GTSinger): w duration median {1000*np.median(A[:,0]):.0f} ms (IQR {1000*np.percentile(A[:,0],25):.0f}-{1000*np.percentile(A[:,0],75):.0f});'
      f' w level re vowel (300-3000 Hz) median {np.nanmedian(A[:,1]):.1f} dB (IQR {np.nanpercentile(A[:,1],25):.1f}..{np.nanpercentile(A[:,1],75):.1f})')
S = [r[3] for r in rows if r[3] is not None]
if S: print(f'  with a note change >= 1 st into the word (n {len(S)}): pitch at the w\'s middle is {np.median(S):.2f} of the way to the vowel\'s note (IQR {np.percentile(S,25):.2f}..{np.percentile(S,75):.2f})')
