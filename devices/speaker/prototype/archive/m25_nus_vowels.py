"""M25 (2026-11-07): vowel formants of the NUS-48E men in running sung (and read) English, from the hand phone labels.
Per labelled vowel token >= 80 ms: F1 / F2 (Praat Burg, max 5 kHz, 5 formants) median over its middle 30-70 %;
per vowel the men's median and IQR. Validated first on a known case (the VTL renders' /i: u: a/ read textbook values,
R23). Statistics only (NUS provenance: CC BY re-upload, see DATA D1). Usage: python3 m25_nus_vowels.py [sing|read]
-> ../renders/m25_nus_vowels_<cond>.json"""
import os, sys, glob, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import m4_consonant_reference as M4
VOW = ('iy', 'ih', 'eh', 'ae', 'aa', 'ah', 'ao', 'uh', 'uw', 'er', 'ow', 'ey', 'ay', 'aw', 'oy')
cond = sys.argv[1] if len(sys.argv) > 1 else 'sing'
out = {v: [] for v in VOW}
for wav in sorted(glob.glob('/home/claude/data/nus_wav/*_%s_*.wav' % cond)):
    singer = os.path.basename(wav).split('_')[0]
    if singer not in M4.MALE: continue
    lbl = os.path.join('/home/claude/data/nus', os.path.basename(wav)[:-4] + '.txt')
    if not os.path.exists(lbl): continue
    snd = parselmouth.Sound(wav); sc = M4.label_scale(int(snd.sampling_frequency))
    fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    for t0, t1, ph in M4.load_labels(lbl):
        if ph not in out or t1 - t0 < 0.08: continue
        a, b = t0 * sc, t1 * sc
        ts = np.linspace(a + 0.3 * (b - a), a + 0.7 * (b - a), 7)
        f1 = np.nanmedian([fo.get_value_at_time(1, t) for t in ts]); f2 = np.nanmedian([fo.get_value_at_time(2, t) for t in ts])
        if np.isfinite(f1) and np.isfinite(f2): out[ph].append((singer, f1, f2))
res = {}
for v, r in out.items():
    if len(r) < 10: continue
    f1 = np.array([x[1] for x in r]); f2 = np.array([x[2] for x in r])
    res[v] = dict(n=len(r), singers=len(set(x[0] for x in r)), F1=[round(float(q)) for q in np.percentile(f1, [25, 50, 75])],
                  F2=[round(float(q)) for q in np.percentile(f2, [25, 50, 75])])
    print('%-3s n %4d  F1 %s  F2 %s' % (v, len(r), res[v]['F1'], res[v]['F2']))
json.dump(dict(source='NUS-48E men, %s, hand labels' % cond, vowels=res), open(os.path.join(HERE, '..', 'renders', 'm25_nus_vowels_%s.json' % cond), 'w'), indent=1)
