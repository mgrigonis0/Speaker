"""d98: listening after the fix: his line | 0.6 s | her line, the same notes (MIDI 53-60), today's defaults (the d97
rounding with the larynx lowered continuously and uu / oo refitted)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd79'))
import numpy as np, d79_listen as L
from scipy.io import wavfile
L.TEXT = "who knew she would sing a song so sweet and low"
L.NOTES = [[m - 7, d] for m, d in [[60, .4], [62, .4], [64, .4], [65, .5], [64, .4], [62, .4], [60, .5], [62, .4], [64, .5], [62, .4], [60, 1.4]]]
os.makedirs(os.path.join(HERE, 'listen'), exist_ok=True)
a, sr = L.sing(dict(os.environ, V2_BODY='male'), '/tmp/d98m.npy'); b, _ = L.sing(dict(os.environ, V2_BODY='female'), '/tmp/d98f.npy')
y = np.concatenate([a / np.abs(a).max(), np.zeros(int(0.6 * sr)), b / np.abs(b).max()]) * 0.5
wavfile.write(os.path.join(HERE, 'listen', 'man_woman_fixed.wav'), sr, (y * 32767).astype(np.int16)); print('ok')
