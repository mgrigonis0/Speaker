"""d110: Praat jitter / shimmer of our held see / saw / so under settings (numba kernel: shimmer lives there only).
    python3 -I d110_pscreen.py BODY TAG K=V ..."""
import os, sys, subprocess, numpy as np, parselmouth
from parselmouth.praat import call
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
body, tag = sys.argv[1], sys.argv[2]; env = dict(a.split('=', 1) for a in sys.argv[3:]); midi = 55 if body == 'male' else 64
CODE = ("import sys, numpy as np; sys.path.insert(0, '.'); import cfg, voice\nout = {}\nfor w in ('see', 'saw', 'so'):\n"
        "    y, sr, a, M = voice.sing(w, [(%d, 1.6)]); out[w] = np.asarray(y, float)\nnp.savez(sys.argv[1], **out)") % midi
fn = '/tmp/d110p_%s_%s.npz' % (body, tag)
subprocess.run([sys.executable, '-c', CODE, fn], cwd=PROTO, env=dict(os.environ, V2_BODY=body, SPEAKER_CORE='numba', **env), check=True, capture_output=True)
D = np.load(fn); J = []; S = []
for w in D.files:
    y = D[w][int(0.5 * 44100):int(1.4 * 44100)]; s = parselmouth.Sound(y / np.abs(y).max(), 44100)
    pp = call(s, 'To PointProcess (periodic, cc)', 70, 900)
    J.append(100 * call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3)); S.append(100 * call([s, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6))
print('%-10s %s jitter %% %.2f  shimmer %% %.2f  (per word %s / %s)' % (tag, body, np.median(J), np.median(S), np.round(J, 2), np.round(S, 2)))
