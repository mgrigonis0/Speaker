"""D25: vowel harmonics-to-noise (Praat cc, 75 Hz floor) mid-vowel 60 ms+; also the >3 kHz noise share. Men: NUS sung
vowels >0.25 s (40); ours: the atlas VCV renders d25o_*_TAG. python3 d25_hnr.py men|TAG"""
import os, sys, glob
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT
def hnr(x, sr):
    s = parselmouth.Sound(x, sr); h = s.to_harmonicity_cc(time_step=0.01, minimum_pitch=75)
    v = h.values[h.values > -100]; return np.median(v) if len(v) else np.nan
tag = sys.argv[1]; H = []
if tag == 'men':
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN or len(H) >= 40: continue
        seg = HB.labels(name); sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav')); k = 0
        for a, b, p in seg:
            if p in HB.VOWELS and b - a > 0.25 and k < 4:
                H.append(hnr(x[int((a + 0.06) * sr):int((b - 0.06) * sr)], sr)); k += 1
else:
    for f in glob.glob(os.path.join(HERE, '..', 'renders', '**', 'd25o_*_%s.wav' % tag), recursive=True):
        sr, x = HB.read_wav(f); H.append(hnr(x, sr))
print(tag, 'n', len(H), 'HNR median %.1f dB (IQR %.1f-%.1f)' % (np.nanmedian(H), np.nanpercentile(H, 25), np.nanpercentile(H, 75)))
