import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, line_probe as LP, asr_suite as A, asr
from scipy.io import wavfile
name, p, tag = sys.argv[1], int(sys.argv[2]), sys.argv[3]
T, N = A.SUITE[name]; med = float(np.median([m for m, d in N])); NN = [(m + (p - med), d) for m, d in N]
y, fs, art = LP.render_ours(T, NN); x = np.nan_to_num(np.asarray(y, float)); fn = '/home/claude/speaker/devices/speaker/renders/d34/%s_%s_%d_%s.wav' % (os.environ.get('V2_BODY', 'male'), name, p, tag)
wavfile.write(fn, int(fs), (x / (np.abs(x).max() + 1e-9) * 0.89 * 32767).astype(np.int16))
hyp = asr.transcribe(fn); print('%s %s %d %s: %.2f  %s' % (os.environ.get('V2_BODY', 'male'), name, p, tag, asr.accuracy(T, hyp), hyp), flush=True)
