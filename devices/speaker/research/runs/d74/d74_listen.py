"""d74: listening pairs, today's rule vs a candidate (RULEBOOK: ears before numbers). Each file: today | 0.6 s | the
candidate, same line, same notes. Lines: the user's "dance music christmas party" at Jaw 0 and Jaw 1 cm, and a line
climbing to G4 on close vowels at Jaw 0.
    python3 -I d74_listen.py NAME 'JAWC_T=..,JAWC_L=..,OPEN_K=..,OPEN_JAW_MAX=..,OPEN_ABOVE=..'  -> listen/*.wav
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d74_model as M
from scipy.io import wavfile

LINES = {
    'party_jaw0': ("dance music christmas party", [(50, .45), (52, .3), (55, .45), (57, .45), (55, .3), (52, .45), (50, .9)], 0.0),
    'party_jaw1': ("dance music christmas party", [(50, .45), (52, .3), (55, .45), (57, .45), (55, .3), (52, .45), (50, .9)], 1.0),
    'high_moon': ("see the moon and you", [(55, .5), (57, .3), (60, .7), (62, .4), (67, 1.2)], 0.0),
}
TODAY = {'JAWC_T': -1.0, 'JAWC_L': 0.0, 'OPEN_K': 1.35, 'OPEN_JAW_MAX': 1.2, 'OPEN_ABOVE': 0.0}


def sing(text, notes, p, sj):
    M.set_params({**p, 'SINGJAW': sj}); os.chdir(M.PROTO)
    try:
        y, sr, art, _ = M.voice.sing(text, notes)
    finally:
        os.chdir(M.cwd)
    return np.asarray(y, float), sr


if __name__ == '__main__':
    name = sys.argv[1]; p = {k: float(v) for k, v in (kv.split('=') for kv in sys.argv[2].split(','))}
    out = os.path.join(HERE, 'listen'); os.makedirs(out, exist_ok=True)
    for ln, (text, notes, sj) in LINES.items():
        a, sr = sing(text, notes, TODAY, sj); b, _ = sing(text, notes, p, sj)
        pk = max(np.abs(a).max(), np.abs(b).max())
        y = np.concatenate([a, np.zeros(int(0.6 * sr)), b]) / pk * 0.5
        wavfile.write(os.path.join(out, '%s_%s.wav' % (ln, name)), sr, (y * 32767).astype(np.int16))
        print(ln, 'written', flush=True)
