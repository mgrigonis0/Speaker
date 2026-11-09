"""R38: consonant hold levels (dB re the median vowel level, 100 Hz-10 kHz) and centroids for a v2 render, vs NUS men (M4)."""
import sys, json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
import scorecard as SCD, lyrics as LY, score as SC, singer as S
def run(line, tag):
    art = SC.build(LY.parse(*SCD.LINES[line]), S.CPS)
    ev = [(ph, a, b) for k, ph, a, b, p in art['events'] if b > a]
    fs, x = wavfile.read('../renders/v2_%s_%s.wav' % (line, tag)); x = x.astype(float)
    x = sosfilt(butter(4, [100, 10000], 'band', fs=fs, output='sos'), x)
    h = int(0.01 * fs); n = len(x) // h; e = np.mean(x[:n * h].reshape(n, h) ** 2, 1); t = (np.arange(n) + 0.5) * 0.01
    tok = np.zeros(n, bool)
    for ph, a, b in ev: tok |= (t > a - 0.03) & (t < b + 0.03)
    loud = 10 * np.log10(e + 1e-20); vow = (~tok) & (loud > np.percentile(loud, 95) - 20)
    ref = 10 * np.log10(np.median(e[vow]))
    out = []
    for ph, a, b in ev:
        seg = x[int(a * fs):int(b * fs)]
        lv = 10 * np.log10(np.mean(seg ** 2) + 1e-20) - ref
        S_ = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / fs)
        cen = (S_ * f).sum() / S_.sum()
        out.append((ph, round(a, 2), round(lv, 1), round(cen)))
    return out
if __name__ == '__main__':
    m4 = json.load(open('../renders/m4_consonant_reference.json'))
    print('NUS men (M4) keys sample:', list(m4.keys())[:5])
    for tag in sys.argv[2:]:
        print(tag, run(sys.argv[1], tag))
