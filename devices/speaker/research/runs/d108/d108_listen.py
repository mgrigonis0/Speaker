"""d108 listening files: the same notes, man then woman, A = today's defaults and B = a candidate (K=V args).
Line: the end of "Row, row, row your boat" (merrily x4, life is but a dream) at G3 tonic, 0.25 s eighths.
    python3 -I d108_listen.py NAME K=V [K=V ...] -> NAME_A_today.wav, NAME_B.wav"""
import os, sys, subprocess, json, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
TEXT = 'merrily merrily merrily merrily life is but a dream'
MEL = [(p, 1) for p in (12, 12, 12, 7, 7, 7, 4, 4, 4, 0, 0, 0)] + [(7, 2), (5, 1), (4, 2), (2, 1), (0, 6)]
if os.environ.get('D108_LINE') == 'start':      # the song's first half (row x3, boat: the o vowels)
    TEXT = 'row row row your boat gently down the stream'
    MEL = [(0, 3), (0, 3), (0, 2), (2, 1), (4, 3), (4, 2), (2, 1), (4, 2), (5, 1), (7, 6)]
NOTES = [(float(os.environ.get('D108_TONIC', 55)) + p, 0.25 * d) for p, d in MEL]
CODE = ("import sys, numpy as np; sys.path.insert(0, '.'); import cfg, voice; y, sr, a, M = voice.sing(%r, %r); "
        "np.save(sys.argv[1], np.asarray(y, float))") % (TEXT, NOTES)
def render(env, body, fn):
    subprocess.run([sys.executable, '-c', CODE, fn], cwd=PROTO, env=dict(os.environ, V2_BODY=body, **env), check=True, capture_output=True)
    y = np.load(fn); return y / (np.abs(y).max() + 1e-9) * 0.8
name = sys.argv[1]; ch = dict(a.split('=', 1) for a in sys.argv[2:]); g = np.zeros(44100)
for tag, env in (('A_today', {}), ('B', ch)):
    a_name = 'listen_A_today%s%s.wav' % ('_start' if os.environ.get('D108_LINE') == 'start' else '', os.environ.get('D108_ATAG', ''))
    if tag == 'A_today' and os.path.exists(os.path.join(HERE, a_name)): continue
    y = render(env, 'male', '/tmp/d108l_m_%s_%s.npy' % (name, tag)) if os.environ.get('D108_ONLY') == 'male' else np.r_[render(env, 'male', '/tmp/d108l_m_%s_%s.npy' % (name, tag)), g, render(env, 'female', '/tmp/d108l_f_%s_%s.npy' % (name, tag))]
    out = os.path.join(HERE, a_name if tag == 'A_today' else 'listen_%s_B.wav' % name)
    wavfile.write(out, 44100, (y * 32767).astype(np.int16)); print(out)
