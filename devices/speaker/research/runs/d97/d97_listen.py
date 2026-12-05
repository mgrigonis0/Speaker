"""d97: listening, rounded vowels lengthening the tract: his line and her line, the same notes (MIDI 53-60):
today | 0.6 s | SPEAKER_RNDLAR 1 + the refitted uu / oo (his: SPEAKER_VOWX d97_male.json; hers: SPEAKER_FEMV84 d97_female.json)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd79'))
import numpy as np, d79_listen as L
from scipy.io import wavfile
L.TEXT = "who knew she would sing a song so sweet and low"
L.NOTES = [[m - 7, d] for m, d in [[60, .4], [62, .4], [64, .4], [65, .5], [64, .4], [62, .4], [60, .5], [62, .4], [64, .5], [62, .4], [60, 1.4]]]
for who, body, ex in (('him', 'male', dict(SPEAKER_VOWX=os.path.join(HERE, 'd97_male.json'))),
                      ('her', 'female', dict(SPEAKER_FEMV84=os.path.join(HERE, 'd97_female.json')))):
    e0 = dict(os.environ, V2_BODY=body); e1 = dict(e0, SPEAKER_RNDLAR='1', **ex)
    a, sr = L.sing(e0, '/tmp/d97a_%s.npy' % who); b, _ = L.sing(e1, '/tmp/d97b_%s.npy' % who)
    pk = max(np.abs(a).max(), np.abs(b).max()); y = np.concatenate([a, np.zeros(int(0.6 * sr)), b]) / pk * 0.5
    wavfile.write(os.path.join(HERE, 'listen', 'rounded_%s.wav' % who), sr, (y * 32767).astype(np.int16)); print(who, 'ok')
