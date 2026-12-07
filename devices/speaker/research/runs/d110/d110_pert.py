"""d110: cycle-to-cycle jitter (local, %) and shimmer (local, %) of held vowels (Praat's measures via parselmouth: the
published norms are in these units), ours vs the real singers on the same song.
    D108_TAG=... python3 -I d110_pert.py [extra json glob for ours]"""
import os, sys, json, glob
import numpy as np
import parselmouth
from parselmouth.praat import call
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'd105')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d105_analyse import VOW
from d110_timbre import load, SR
SETS = [('real_straight', '/home/claude/data/d105/vs_*_straight.json'), ('ours', '/home/claude/data/d108%s/ours_*.json' % os.environ.get('D108_TAG', ''))]
out = {}
for name, pat in SETS:
    for fj in sorted(glob.glob(pat)):
        d = json.load(open(fj)); tk = d['take']; y = load(tk['f']); sg = tk['singer'].replace('ours_', '')
        for p in d['phrases']:
            for q in p['ph']:
                if q[0] not in VOW or q[3] - q[2] < 0.35: continue
                a, b = q[2] + 0.2 * (q[3] - q[2]), q[3] - 0.2 * (q[3] - q[2])
                s = parselmouth.Sound(y[int(a * SR):int(b * SR)], SR)
                pp = call(s, 'To PointProcess (periodic, cc)', 70, 900)
                j = call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3)
                sh = call([s, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6)
                if np.isfinite(j) and np.isfinite(sh): out.setdefault((name, sg), []).append((100 * j, 100 * sh))
for sex in ('male', 'female'):
    for name in ('real_straight', 'ours'):
        per = [np.median(v, 0) for (n, s), v in out.items() if n == name and s.startswith(sex) and len(v) >= 3]
        if per:
            a = np.array(per); print('%-6s %-13s jitter %% median %.2f [%.2f..%.2f]  shimmer %% median %.2f [%.2f..%.2f]  (%d singers)' % (sex, name, np.median(a[:, 0]), a[:, 0].min(), a[:, 0].max(), np.median(a[:, 1]), a[:, 1].min(), a[:, 1].max(), len(a)))
