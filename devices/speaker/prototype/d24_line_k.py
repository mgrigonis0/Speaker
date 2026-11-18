"""D24: the k of "the cold night" in the moon line against the men's k before a back rounded vowel (ow ao uw, NUS sung):
the release's band shares (d24_burst's window and bands), its level re the vowel, and the VOT and breath level
(d24_vot). Also writes the line. [switches] python3 d24_line_k.py TAG"""
import os, sys, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT, d24_burst as DB, d24_vot as DV, line_probe as LP, lines as LN
from scipy.io import wavfile
tag = sys.argv[1]
if tag == 'men':
    R = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        seg = HB.labels(name); x = None
        for i in range(len(seg) - 1):
            a, b, p = seg[i]
            if p != 'k' or seg[i + 1][2] not in ('ow', 'ao', 'uw', 'aa') or seg[i + 1][1] - seg[i + 1][0] < 0.1: continue
            if x is None: sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
            c0, d0 = seg[i + 1][:2]; vt, br, rl = DV.vot(x, sr, a, b, d0, True)
            if not np.isfinite(rl): continue
            sh, lv = DB.shares(x[int((rl - 0.004) * sr):int((rl + 0.020) * sr)], sr)
            _, lvv = DB.shares(x[int((c0 + 0.4 * (d0 - c0)) * sr):int((c0 + 0.4 * (d0 - c0) + 0.024) * sr)], sr)
            R.append(np.r_[sh, lv - lvv, vt, br, (b - rl) * 1000])
    R = np.array(R, float); print('men k before ow ao uw aa n %d: shares %s  level %.1f | VOT %.0f ms breath %.1f dB | label end - detected release %.0f ms' %
                                   (len(R), np.round(np.nanmedian(R[:, :4], 0), 1), np.nanmedian(R[:, 4]), np.nanmedian(R[:, 5]), np.nanmedian(R[:, 6]), np.nanmedian(R[:, 7])))
    sys.exit()
y, fs, art = LP.render_ours(*LN.LINES['moon']); x = np.asarray(y, float); sr = int(fs)
wavfile.write(os.path.join(HERE, '..', 'renders', 'd24', 'moon_%s.wav' % tag), sr, (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
b = [t for t, p in art['releases'] if p == 'k'][0]
sh, lv = DB.shares(x[int((b - 0.004) * sr):int((b + 0.020) * sr)], sr)
_, lvv = DB.shares(x[int((b + 0.12) * sr):int((b + 0.144) * sr)], sr)
v = DV.vot(x, sr, b - 0.06, b, b + 0.3)
print('%s: k shares %s  level %.1f | VOT %.0f ms breath %.1f dB' % (tag, np.round(sh, 1), lv - lvv, v[0], v[1]))
