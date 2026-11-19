"""D25: how a voice starts after a voiceless stop — the rise of the >2 kHz envelope (2 ms frames) from the voice onset:
level at 0-2, 2-4, 4-8, 8-16 ms after onset re the vowel 40-70 ms later; onset = first Praat-voiced frame after the release.
Men: NUS sung, p t k before a vowel. Ours: the atlas VCVs (a i u) and the moon line's k. [switches] python3 d25_onset.py TAG"""
import os, sys, glob
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT, d24_vot as DV
from scipy.signal import butter, sosfiltfilt
WIN = [(0, 2), (2, 4), (4, 8), (8, 16)]
def rise(x, sr, rel, vend):
    P = parselmouth.Sound(x, sr).to_pitch_ac(time_step=0.001, pitch_floor=60, pitch_ceiling=500)
    t = np.arange(rel + 0.005, min(vend, rel + 0.2), 0.001); f = np.array([P.get_value_at_time(u) for u in t])
    if not np.isfinite(f).any(): return None
    on = t[np.where(np.isfinite(f))[0][0]] - 0.006    # the autocorrelation needs ~1.5 periods: back off
    h = sosfiltfilt(butter(4, 2000, 'high', fs=sr, output='sos'), x)
    def lv(a, b): return 10 * np.log10(np.mean(h[int((on + a / 1000) * sr):int((on + b / 1000) * sr)] ** 2) + 1e-20)
    ref = lv(40, 70); pre = lv(-12, -2)
    return [pre - ref] + [lv(a, b) - ref for a, b in WIN]
tag = sys.argv[1]
if tag == 'men':
    R = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        seg = HB.labels(name); x = None
        for i in range(1, len(seg) - 1):
            a, b, p = seg[i]
            if p in ('p', 't', 'k') and seg[i + 1][2] in HB.VOWELS and seg[i + 1][1] - seg[i + 1][0] > 0.12 and len(R) < 80:
                if x is None: sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
                o = max(0, int((a - 0.1) * sr)); xs = x[o:int((seg[i + 1][1] + 0.1) * sr)]; t0 = o / sr
                v = DV.vot(xs, sr, a - t0, b - t0, seg[i + 1][1] - t0, True)
                if np.isfinite(v[2]):
                    r = rise(xs, sr, v[2], seg[i + 1][1] - t0)
                    if r: R.append(r)
    R = np.array(R); print('men n %d: breath before %.1f | after onset %s dB re vowel (2 kHz up)' % (len(R), np.median(R[:, 0]), np.round(np.median(R[:, 1:], 0), 1)))
else:
    R = []
    for c in ('p', 't', 'k'):
        for v in AT.CTX:
            seg = AT.vcv(v, c, AT.load_refs()[c]['dur']); path, s = AT.render_seg(seg, 'd25o_%s_%s_%s' % (v, c, tag))
            sr, x = HB.read_wav(path); r = rise(x, sr, s[1][1], s[2][1])
            if r: R.append(r)
    R = np.array(R); print('%s n %d: breath before %.1f | after onset %s dB re vowel' % (tag, len(R), np.median(R[:, 0]), np.round(np.median(R[:, 1:], 0), 1)))
    for c_ in range(len(R)): pass
