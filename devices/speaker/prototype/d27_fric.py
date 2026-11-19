"""D27: fricatives full band (NUS men, 44.1 kHz; LibriSpeech is 16 kHz and hides >8 kHz): level re the next vowel's
middle (Praat intensity), centroid 1-7.5 kHz, and the >8 kHz share of the fricative's energy.  python3 d27_fric.py men
| python3 d27_fric.py ours WAV... (bench renders, fricative before a vowel)"""
import os, sys, glob
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT
FR = ('f', 'v', 's', 'z', 'sh', 'th', 'dh', 'hh')
def meas(x, sr, a, b, va, vb):
    s = parselmouth.Sound(np.asarray(x, float), sr); I = s.to_intensity(minimum_pitch=75, time_step=0.003)
    seg = np.asarray(x[int((a + 0.25 * (b - a)) * sr):int((b - 0.25 * (b - a)) * sr)], float)
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / sr)
    band = (f > 1000) & (f < 7500); cen = np.sum(P[band] * f[band]) / np.sum(P[band])
    hf = 10 * np.log10(P[f > 8000].sum() / P.sum())
    return [cen, (I.get_value((a + b) / 2) or np.nan) - (I.get_value((va + vb) / 2) or np.nan), hf]
if __name__ == '__main__' and sys.argv[1] == 'men':
    R = {}
    for fn in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*.txt'))):
        name = os.path.basename(fn)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        seg = HB.labels(name); x = None
        for i in range(len(seg) - 1):
            a, b, p = seg[i]
            if p in FR and seg[i + 1][2] in HB.VOWELS and b - a > 0.04 and len(R.get(p, [])) < 40:
                if x is None: sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
                R.setdefault(p, []).append(meas(x, sr, a, b, *seg[i + 1][:2]))
    for p in FR:
        if p in R: m = np.nanmedian(R[p], 0); print('men %-3s n %2d centroid %5.0f  level %6.1f dB  >8 kHz share %6.1f dB' % (p, len(R[p]), m[0], m[1], m[2]))
