"""d107 listening pair: our man on the test line, A = today's defaults, B = one change (env given as K=V args).
    python3 -I d107_listen.py OUT.wav K=V [K=V ...]"""
import os, sys, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
TEXT = "bright jungle voices"; NOTES = [[57, .6], [55, .45], [53, .45], [57, .6], [55, 1.2]]
CODE = ("import sys, numpy as np; sys.path.insert(0, '.'); import cfg, voice; y, sr, a, M = voice.sing(%r, %r); "
        "np.save(sys.argv[1], np.asarray(y, float))") % (TEXT, [tuple(n) for n in NOTES])
def render(env, fn):
    subprocess.run([sys.executable, '-c', CODE, fn], cwd=PROTO, env=dict(os.environ, V2_BODY='male', **env), check=True, capture_output=True)
    y = np.load(fn); return y / (np.abs(y).max() + 1e-9) * 0.8
ch = dict(a.split('=', 1) for a in sys.argv[2:])
A = render({}, '/tmp/d107_A.npy'); B = render(ch, '/tmp/d107_B.npy')
wavfile.write(sys.argv[1], 44100, (np.r_[A, np.zeros(44100), B] * 32767).astype(np.int16)); print('ok')
