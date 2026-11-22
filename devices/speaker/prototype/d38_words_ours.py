"""d38: the same w measures on OUR render of "I love you more than words can say" (typed line, default body)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import line_probe as LP, parselmouth
from scipy.signal import butter, sosfiltfilt
text = 'I love you more than words can say'
notes = [(62, 0.5), (64, 0.5), (66, 0.5), (67, 0.9), (66, 0.5), (69, 0.9), (67, 0.5), (66, 1.2)]
y, sr, art = LP.render_ours(text, notes)
y = np.asarray(y, float)
ev = [(k, ph, a, b) for k, ph, a, b, p in art['events']]
w = [e for e in ev if e[1] == 'w']; print('w events', w)
vt = art.get('vowel_targets') or []
band = sosfiltfilt(butter(4, [300, 3000], 'bandpass', fs=sr, output='sos'), y)
def lev(a, b):
    s = band[int(a * sr):int(b * sr)]; return 10 * np.log10(np.mean(s ** 2) + 1e-20)
p = parselmouth.Sound(y, sr).to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=600)
tt = p.xs(); f0 = p.selected_array['frequency']
def pl(a, b):
    m = (tt >= a) & (tt <= b) & (f0 > 0); return np.median(12 * np.log2(f0[m])) if m.sum() > 3 else None
for k, ph, a, b in w:
    nxt = sorted([e for e in ev if e[2] > b + 0.01], key=lambda e: e[2])
    vend = nxt[0][2] if nxt else b + 0.4
    print(f'w hold {a:.3f}-{b:.3f} ({1000*(b-a):.0f} ms); following vowel {b:.3f}-{vend:.3f}')
    print(f'  w level re vowel (300-3000 Hz, hold vs vowel middle): {lev(a, b) - lev(b + 0.3*(vend-b), b + 0.7*(vend-b)):.1f} dB')
    prev, vow, mid = pl(a - 0.35, a - 0.12), pl(b + 0.3*(vend-b), b + 0.7*(vend-b)), pl(a + 0.4*(b-a), a + 0.6*(b-a))
    if None not in (prev, vow, mid) and abs(vow - prev) >= 1: print(f'  pitch at the w middle: {(mid-prev)/(vow-prev):.2f} of the way to the vowel note')
