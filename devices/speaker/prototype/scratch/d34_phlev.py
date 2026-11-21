import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, line_probe as LP, asr_suite as A
from scipy.signal import butter, sosfiltfilt
name, p = sys.argv[1], float(sys.argv[2])
T, N = A.SUITE[name]; med = float(np.median([m for m, d in N])); NN = [(m + (p - med), d) for m, d in N]
y, fs, art = LP.render_ours(T, NN); x = np.nan_to_num(np.asarray(y, float)); fs = int(fs)
hb = sosfiltfilt(butter(4, [2000, 8000], 'bandpass', fs=fs, output='sos'), x)
L = lambda s, a, b: 10 * np.log10(np.mean(s[int(a * fs):max(int(b * fs), int(a * fs) + 1)] ** 2) + 1e-20)
ref = L(x, 0, len(x) / fs) ; refh = L(hb, 0, len(x) / fs)
out = []
for e in art["events"][:int(os.environ.get("NEV","12"))]:
    out.append('%s:%+.0f/%+.0f' % (e[1], L(x, e[2], e[3]) - ref, L(hb, e[2], e[3]) - refh))
print(os.environ.get('V2_VOICE', 'm'), p, ' '.join(out))
import parselmouth
P = parselmouth.Sound(x, fs).to_pitch(time_step=0.005, pitch_floor=max(60, 440 * 2 ** ((p - 69) / 12) / 2), pitch_ceiling=1500)
pt = P.xs(); pf = P.selected_array['frequency']
o2 = []
for e in art["events"][:int(os.environ.get("NEV","12"))]:
    s_ = (pt >= e[2]) & (pt < e[3]); v = pf[s_]
    o2.append('%s:%.0f%%@%.0f' % (e[1], 100 * np.mean(v > 0) if len(v) else -1, np.median(v[v > 0]) if (v > 0).any() else 0))
print('  voicing', ' '.join(o2))
