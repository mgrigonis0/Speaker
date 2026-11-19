import sys, os; sys.path.insert(0,'.')
import numpy as np, line_probe as LP
from scipy.io import wavfile
T = 'Hold my hand and sing me home tonight'
N = [(52, .7), (50, .4), (52, .7), (50, .35), (53, .7), (52, .4), (50, .9), (48, .4), (47, 1.4)]
y, fs, art = LP.render_ours(T, N); y = np.asarray(y, float)
wavfile.write('../renders/d27/lines/hand_%s.wav' % sys.argv[1], 44100, (y / np.abs(y).max() * 0.89 * 32767).astype(np.int16))
