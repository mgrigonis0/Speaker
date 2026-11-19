import sys; sys.path.insert(0,'.')
# usage: env $(cat ../sets/I.env) RDIR=d27/lines python3 render_lines.py TAG  -> renders/RDIR/{moon,row,sells}_TAG.wav
import numpy as np, line_probe as LP, lines as LN
from scipy.io import wavfile
for k in ('moon','row','sells'):
    y,fs,art=LP.render_ours(*LN.LINES[k]); y=np.asarray(y,float)
    wavfile.write('../renders/'+__import__('os').environ.get('RDIR','d8')+'/%s_%s.wav'%(k,sys.argv[1]),44100,(y/np.abs(y).max()*0.89*32767).astype(np.int16))
