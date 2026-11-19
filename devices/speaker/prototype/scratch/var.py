import sys, os; sys.path.insert(0,'.')
import numpy as np, lines as LN, d14_line_f0 as L
from scipy.io import wavfile
ug,f0,cmd,art,y=L.render(*LN.LINES['moon'], ear=True)
wavfile.write('/tmp/var_%s.wav'%sys.argv[1],44100,(y/np.abs(y).max()*0.89*32767).astype(np.int16))
