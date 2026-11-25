"""d46: vowels' tuning re the written note and the pitch path through each sung vowel >= 0.3 s (ours: notes from the
plan; GTSinger: its scores). Per vowel: the median cents re the note over the middle 50 %, the spread (p90 - p10) there,
the start (first 50 ms), the largest excursion re the note anywhere in the vowel.
    python3 d46_tune.py ours:TAG [ours:TAG2 ...] [--list]"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parselmouth, d44_corpus as C
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
ONLY = os.environ.get('ONLY')
rows = []
for src in [a for a in sys.argv[1:] if not a.startswith('--')]:
    for u in C.utterances(src):
        if ONLY and u['id'].split('/')[-1] not in ONLY.split(','): continue
        if u['sex'] != 'M' or u['mode'] != 'sung' or not u['notes']: continue
        x, sr = u['load'](); x = np.asarray(x, float); x /= np.abs(x).max() + 1e-9
        pt = parselmouth.Sound(x, sr).to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=900); ts = np.array(pt.xs()); f = pt.selected_array['frequency']
        for a, b, p in u['phones']:
            if p not in V or b - a < 0.3: continue
            nt = [n for n in u['notes'] if n[0] <= 0.5 * (a + b) < n[1]]
            if not nt: continue
            d = b - a; mv = (ts >= a) & (ts <= b) & (f > 0)
            if mv.sum() < 20: continue
            ref = 440 * 2 ** ((nt[0][2] - 69) / 12); c = 1200 * np.log2(f[mv] / ref); c = (c + 600) % 1200 - 600; t = ts[mv]
            mid = (t >= a + 0.25 * d) & (t <= b - 0.25 * d)
            if mid.sum() < 10: continue
            rows.append(dict(src=src, utt=u['id'].split('/')[-1], t=round(a, 2), ph=p, tune=float(np.median(c[mid])),
                             spread=float(np.percentile(c[mid], 90) - np.percentile(c[mid], 10)),
                             start=float(np.median(c[t < t[0] + 0.05])), worst=float(c[np.argmax(np.abs(c))])))
d = pd.DataFrame(rows)
print(d.groupby('src').agg(n=('tune', 'size'), tune_abs=('tune', lambda v: np.median(np.abs(v))), off50=('tune', lambda v: np.mean(np.abs(v) > 50)),
                           spread=('spread', 'median'), start_abs=('start', lambda v: np.median(np.abs(v))), start200=('start', lambda v: np.mean(np.abs(v) > 200)),
                           worst_abs=('worst', lambda v: np.median(np.abs(v))), worst300=('worst', lambda v: np.mean(np.abs(v) > 300))).round(2).to_string())
if '--list' in sys.argv:
    print(d[(d.tune.abs() > 50) | (d.worst.abs() > 300)].round(0).to_string(index=False))
