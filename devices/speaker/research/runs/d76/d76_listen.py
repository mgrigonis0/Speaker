"""d76: listening pairs, today | 0.6 s | candidate: a sung line ("I will sing you a song of the sea") with long notes,
at the knob's default depth (18 c) and at 60 c.   python3 -I d76_listen.py NAME 'K=V,...'"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'd74'))
import d74_model as M
from scipy.io import wavfile
TEXT = "I will sing you a song of the sea"; NOTES = [(50, .5), (52, .3), (55, 1.2), (53, .4), (52, .4), (50, 1.0), (48, .3), (47, .3), (45, 1.8)]
TODAY = {'VIB2_RATE': 5.45, 'VIB2_SINE': 0.3, 'VIB2_EXT_SD': 0.6, 'VIB2_DELAY': 0.2, 'VIB2_Q': 2.8}


def sing(p, depth):
    M.set_params({**p, 'VIB2_EXT': depth, 'SINGJAW': 0.0}); os.chdir(M.PROTO)
    try:
        y, sr, _, _ = M.voice.sing(TEXT, NOTES)
    finally:
        os.chdir(M.cwd)
    return np.asarray(y, float), sr


if __name__ == '__main__':
    name = sys.argv[1]; p = {k: float(v) for k, v in (kv.split('=') for kv in sys.argv[2].split(','))}
    out = os.path.join(HERE, 'listen'); os.makedirs(out, exist_ok=True)
    for depth in (18.0, 60.0):
        a, sr = sing(TODAY, depth); b, _ = sing(p, depth); pk = max(np.abs(a).max(), np.abs(b).max())
        y = np.concatenate([a, np.zeros(int(0.6 * sr)), b]) / pk * 0.5
        wavfile.write(os.path.join(out, 'vib%d_%s.wav' % (depth, name)), sr, (y * 32767).astype(np.int16)); print(depth, flush=True)
