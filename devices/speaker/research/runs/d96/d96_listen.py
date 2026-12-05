"""d96: man | 0.8 s | woman (as d93; argv: extra env for her), today's defaults, the SAME notes (the user 22:09: compare at the same height), in the range
both sing (F3-G4 shifted to F3-C4: MIDI 53-60). Line as d92."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd79'))
import numpy as np, d79_listen as L
from scipy.io import wavfile
L.TEXT = "life is but a dream gently down the stream a good day to dance"
L.NOTES = [[m - 7, d] for m, d in [[67, .5], [65, .3], [64, .5], [62, .3], [60, .9], [64, .4], [62, .3], [64, .5], [65, .3], [67, .9], [64, .3], [62, .45], [64, .45], [62, .3], [60, 1.2]]]
ex = dict((k, v) for k, v in [a.split('=', 1) for a in sys.argv[2:]])
a, sr = L.sing(dict(os.environ, V2_BODY='male'), '/tmp/d93m.npy'); b, _ = L.sing(dict(os.environ, V2_BODY='female', **ex), '/tmp/d93f.npy')
y = np.concatenate([a / np.abs(a).max(), np.zeros(int(0.8 * sr)), b / np.abs(b).max()]) * 0.5
wavfile.write(os.path.join(HERE, 'listen', sys.argv[1] + '.wav'), sr, (y * 32767).astype(np.int16)); print('ok')
