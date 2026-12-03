"""d75: listening pairs, today | 0.6 s | candidate: the user's line (his pitches, Jaw 0) and Row row row (four lines,
each its own render, 0.3 s apart, an octave down at crotchet = 60).   python3 -I d75_listen.py NAME 'K=V,...'"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'd74'))
import d74_model as M, d75_model as MM, d75_lines as L, d75_user as U
from scipy.io import wavfile
OFF = {'LINE_FINAL': 0.0, 'LINE_HILOUD': 0.0}


def sing(text, notes, p):
    M.set_params({**p, 'SINGJAW': 0.0}); os.chdir(M.PROTO)
    try:
        y, sr, _, _ = M.voice.sing(text, notes)
    finally:
        os.chdir(M.cwd)
    return np.asarray(y, float), sr


def row(p):
    parts = []; k0 = 0
    for line in MM.lines_of(L.ROW):
        y, sr = sing(MM.words('row', line, k0), [(m + MM.SHIFT, b) for m, b, s, l in line], p); k0 += len(line)
        parts += [y, np.zeros(int(0.3 * sr))]
    return np.concatenate(parts), sr


if __name__ == '__main__':
    name = sys.argv[1]; p = {k: float(v) for k, v in (kv.split('=') for kv in sys.argv[2].split(','))}
    out = os.path.join(HERE, 'listen'); os.makedirs(out, exist_ok=True)
    for tag, fn in (('userline', lambda q: sing(U.TEXT, U.NOTES, q)), ('row', row)):
        a, sr = fn(OFF); b, _ = fn(p); pk = max(np.abs(a).max(), np.abs(b).max())
        y = np.concatenate([a, np.zeros(int(0.6 * sr)), b]) / pk * 0.5
        wavfile.write(os.path.join(out, '%s_%s.wav' % (tag, name)), sr, (y * 32767).astype(np.int16)); print(tag, flush=True)
