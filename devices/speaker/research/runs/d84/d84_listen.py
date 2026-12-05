"""d84: listening, her line: today | 0.6 s | her own five vowel postures (SPEAKER_FEMV84). Her other settings as the
default (d79 folds, d82 breath; the high-note rule still the men's: step 4)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd79'))
import numpy as np, d79_listen as L
from scipy.io import wavfile
L.TEXT = "who knew she would sing a song so sweet and low"
L.NOTES = [[60, .4], [62, .4], [64, .4], [65, .5], [64, .4], [62, .4], [60, .5], [62, .4], [64, .5], [62, .4], [60, 1.4]]
e0 = dict(os.environ, V2_BODY='female'); e1 = dict(e0, SPEAKER_FEMV84=os.path.join(HERE, 'd84_vowels.json'))
a, sr = L.sing(e0, '/tmp/d84a.npy'); b, _ = L.sing(e1, '/tmp/d84b.npy')
pk = max(np.abs(a).max(), np.abs(b).max()); y = np.concatenate([a, np.zeros(int(0.6 * sr)), b]) / pk * 0.5
os.makedirs(os.path.join(HERE, 'listen'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'listen', 'her_vowels.wav'), sr, (y * 32767).astype(np.int16)); print('ok')
