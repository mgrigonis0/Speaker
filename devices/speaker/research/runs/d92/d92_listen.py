"""d92: listening, the d / t / b releases (her and the man): today | 0.6 s | releases as slits (V2_RELSLIT 2 cm), their
noise rising at once (V2_RELTAU 0.3 ms), the release's transient x10 (V2_RELG 10). Both through the numba core (the C++
core does not have the change yet)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd79'))
import numpy as np, d79_listen as L
from scipy.io import wavfile
L.TEXT = "life is but a dream gently down the stream a good day to dance"
N = [[67, .5], [65, .3], [64, .5], [62, .3], [60, .9], [64, .4], [62, .3], [64, .5], [65, .3], [67, .9], [64, .3], [62, .45], [64, .45], [62, .3], [60, 1.2]]
new = dict(V2_RELSLIT='2', V2_RELG='3')   # second try (the user: B 'clicky'): no instant onset, gain 3
for who, body, sh in (('her', 'female', 0), ('him', 'male', -12)):
    L.NOTES = [[m + sh, d] for m, d in N]
    e0 = dict(os.environ, V2_BODY=body, SPEAKER_CORE='numba'); e1 = dict(e0, **new)
    a, sr = L.sing(e0, '/tmp/d92a_%s.npy' % who); b, _ = L.sing(e1, '/tmp/d92b_%s.npy' % who)
    pk = max(np.abs(a).max(), np.abs(b).max()); y = np.concatenate([a, np.zeros(int(0.6 * sr)), b]) / pk * 0.5
    wavfile.write(os.path.join(HERE, 'listen', 'releases2_%s.wav' % who), sr, (y * 32767).astype(np.int16)); print(who, 'ok')
