import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, line_probe as LP, d27_bench as B
from scipy.signal import butter, sosfiltfilt
out = []
for w in ('love', 'feel', 'voice', 'free', 'five'):
    y, fs, art = LP.render_ours(w, B.notes_for(w)); x = np.nan_to_num(np.asarray(y, float)); fs = int(fs)
    hb = sosfiltfilt(butter(4, [300, 11000], 'bandpass', fs=fs, output='sos'), x)
    for e in art['events']:
        if e[1] in ('f', 'v'):
            a, b = e[2] + 0.25 * (e[3] - e[2]), e[3] - 0.25 * (e[3] - e[2]); seg = x[int(a * fs):int(b * fs)]
            S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / fs); m = (f > 1000) & (f < 7500)
            cen = (S[m] * f[m]).sum() / S[m].sum()
            # vowel: loudest 30 ms frame of the word
            fr = int(0.03 * fs); lv = [np.mean(hb[i:i + fr] ** 2) for i in range(0, len(hb) - fr, fr)]
            lev = 10 * np.log10(np.mean(hb[int(a * fs):int(b * fs)] ** 2) / max(lv))
            out.append('%s %s %.0f/%.1f' % (w, e[1], cen, lev))
print(os.environ.get('TAG', ''), ' | '.join(out), flush=True)
