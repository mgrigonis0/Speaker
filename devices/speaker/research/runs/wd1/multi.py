"""wd1: several lines in one process (one start-up). python3 multi.py SEX OUTDIR KEY KEY ..  (settings from the environment)"""
import os, sys, time
sex, out, keys = sys.argv[1], sys.argv[2], sys.argv[3:]; os.environ['V2_BODY'] = sex
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import newlines as NL, devlines as DL
L = {**NL.LINES, **DL.LINES, **DL.CHECK}; os.chdir(NL.PROTO); sys.path.insert(0, NL.PROTO); t0 = time.time()
import numpy as np, cfg, voice, v2
from scipy.io import wavfile
os.makedirs(out, exist_ok=True)
for k in keys:
    f = '%s/%s_%s.wav' % (out, sex, k)
    if os.path.exists(f): continue
    y, sr, _, _ = voice.sing(L[k], NL.notes(L[k], sex)); y = np.asarray(y, float); wavfile.write(f + '.tmp', sr, (0.8 * y / np.abs(y).max() * 32767).astype(np.int16)); os.replace(f + '.tmp', f)
    if os.environ.get('MULTI_T'): print(k, '%.1f s' % (time.time() - t0), v2.CORE_LAST[0], flush=True)
