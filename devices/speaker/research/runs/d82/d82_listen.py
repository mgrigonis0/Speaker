"""d82: listening, her line: today (body-size breath off) | 0.6 s | her breath by her size (SPEAKER_BREATH_FLEN=1)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd79'))
import numpy as np, d79_listen as L
from scipy.io import wavfile
e0 = dict(os.environ, V2_BODY='female', SPEAKER_BREATH_FLEN='0'); e1 = dict(e0, SPEAKER_BREATH_FLEN='1')
a, sr = L.sing(e0, '/tmp/d82a.npy'); b, _ = L.sing(e1, '/tmp/d82b.npy')
pk = max(np.abs(a).max(), np.abs(b).max()); y = np.concatenate([a, np.zeros(int(0.6 * sr)), b]) / pk * 0.5
os.makedirs(os.path.join(HERE, 'listen'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'listen', 'her_breath.wav'), sr, (y * 32767).astype(np.int16))
print('levels (rms dB): today %.1f, new %.1f' % (20 * np.log10(np.sqrt(np.mean(a ** 2))), 20 * np.log10(np.sqrt(np.mean(b ** 2)))))
