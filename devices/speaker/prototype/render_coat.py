import sys, os; sys.path.insert(0,'.')
import numpy as np, line_probe as LP
from scipy.io import wavfile
T = 'Take my coat and walk the long road home'
N = [(50, .5), (50, .35), (52, .8), (52, .35), (53, .6), (52, .35), (50, .8), (48, .6), (48, 1.3)]
y, fs, art = LP.render_ours(T, N); y = np.asarray(y, float)
wavfile.write('../renders/d25/coat_%s.wav' % sys.argv[1], 44100, (y / np.abs(y).max() * 0.89 * 32767).astype(np.int16))
