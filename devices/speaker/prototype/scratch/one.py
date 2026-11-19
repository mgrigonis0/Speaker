import sys, numpy as np
sys.path.insert(0,'.')
import line_probe as LP, lines as LN
from scipy.io import wavfile
text, notes = LN.LINES['moon']; y, fs, art = LP.render_ours(text, notes); x = np.asarray(y, float)
wavfile.write(sys.argv[1], 44100, (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
