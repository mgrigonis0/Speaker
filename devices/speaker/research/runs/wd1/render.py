"""wd1: render lines with today's defaults. python3 render.py SEX KEY OUT.wav  (KEY: n1.. or row)"""
import os, sys
sex, key, out = sys.argv[1:4]; os.environ['V2_BODY'] = sex
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import newlines as NL, devlines as DL; DL.LINES.update(DL.CHECK); DL.LINES.update(DL.CHECK)
os.chdir(NL.PROTO); sys.path.insert(0, NL.PROTO)
import numpy as np, cfg, voice
from scipy.io import wavfile
if key == 'row':
    text = 'row row row your boat gently down the stream'
    mel = [(0, 3), (0, 3), (0, 2), (2, 1), (4, 3), (4, 2), (2, 1), (4, 2), (5, 1), (7, 6)]
    N = [(NL.TONIC[sex] + p, .25 * d) for p, d in mel]
else:
    text = {**NL.LINES, **DL.LINES}[key]; N = NL.notes(text, sex)
y, sr, _, _ = voice.sing(text, N); y = np.asarray(y, float)
wavfile.write(out, sr, (0.8 * y / np.abs(y).max() * 32767).astype(np.int16)); print(sex, key, len(N), '%.1f s' % (len(y) / sr), flush=True)
