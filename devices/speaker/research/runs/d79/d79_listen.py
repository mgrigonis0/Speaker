"""d79: listening, the female body: today | 0.6 s | candidate, a line at women's pitches (fresh process each).
    python3 -I d79_listen.py NAME 'XR1=..,XR2=..,CHINK=..,PHI=..,SKEW=..'"""
import json, os, subprocess, sys
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
TEXT = "I will sing you a song of the sea"; NOTES = [[62, .5], [64, .3], [67, 1.2], [65, .4], [64, .4], [62, 1.0], [60, .3], [59, .3], [57, 1.8]]
CODE = ("import sys, json, numpy as np; sys.path.insert(0, '.'); import cfg, voice; t, n = json.loads(sys.argv[1]); "
        "y, sr, a, M = voice.sing(t, [tuple(x) for x in n]); np.save(sys.argv[2], np.asarray(y, float)); print(sr)")


def sing(env, out):
    r = subprocess.run([sys.executable, '-c', CODE, json.dumps([TEXT, NOTES]), out], cwd=PROTO, env=env, capture_output=True, text=True)
    return np.load(out), int(r.stdout.strip().splitlines()[-1])


if __name__ == '__main__':
    name = sys.argv[1]; u = {k: float(v) for k, v in (kv.split('=') for kv in sys.argv[2].split(','))}
    e0 = dict(os.environ, V2_BODY='female'); e1 = dict(e0); e1.update({'V2_GEO_' + k: str(v) for k, v in u.items()})
    a, sr = sing(e0, '/tmp/d79a.npy'); b, _ = sing(e1, '/tmp/d79b.npy')
    pk = max(np.abs(a).max(), np.abs(b).max()); y = np.concatenate([a, np.zeros(int(0.6 * sr)), b]) / pk * 0.5
    os.makedirs(os.path.join(HERE, 'listen'), exist_ok=True)
    wavfile.write(os.path.join(HERE, 'listen', 'her_%s.wav' % name), sr, (y * 32767).astype(np.int16)); print(name)
