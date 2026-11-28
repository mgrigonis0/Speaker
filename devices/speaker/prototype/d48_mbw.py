"""d48: the nasal murmur's resonances and their damping, singers vs ours. Per m / n / ng token (middle 60 %, >= 50 ms):
Praat Burg formants (5 to 5 kHz, 25 ms window) F1..F3 and B1..B3, medians over the middle frames; and the murmur's
low-band level re the following (else preceding) vowel's middle.    python3 d48_mbw.py nus gt ours:TAG ... (men, sung)"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, parselmouth
rows = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        if not any(p in ('m', 'n', 'ng') for _, _, p in ph): continue
        try:
            x, sr = u['load'](); s = parselmouth.Sound(np.asarray(x, float), sr)
            fm = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000, window_length=0.025)
        except Exception: continue
        for a, b, p in ph:
            if p not in ('m', 'n', 'ng') or b - a < 0.05: continue
            ts = np.arange(a + 0.2 * (b - a), b - 0.2 * (b - a), 0.005)
            r = dict(src=src, ph=p)
            for k in (1, 2, 3):
                f = [fm.get_value_at_time(k, t) for t in ts]; bw = [fm.get_bandwidth_at_time(k, t) for t in ts]
                r['F%d' % k] = np.nanmedian(f); r['B%d' % k] = np.nanmedian(bw)
            rows.append(r)
d = pd.DataFrame(rows)
print(d.groupby(['ph', 'src'])[['F1', 'B1', 'F2', 'B2', 'F3', 'B3']].median().round(0).assign(count=d.groupby(['ph', 'src']).size()).to_string())
