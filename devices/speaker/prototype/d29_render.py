"""d29: render the s-w check lines with the current environment as TAG: renders/d29/{sw,sells,coat,wr}_TAG.wav"""
import os, sys
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import line_probe as LP, lines as LN, d28_sw as D, d26_glide as G, d27_bench as B
tag = sys.argv[1]; which = sys.argv[2].split(',') if len(sys.argv) > 2 else ['sw', 'sells']
L = {'we': ('we', [(50, 0.8)]), 'moon': LN.LINES['moon'], 'sweet': ('sweet', B.notes_for('sweet')), 'sw': D.LINES['sw'], 'sells': LN.LINES['sells'], 'coat': G.LINES['coat'], 'wr': G.LINES['wr']}
OUTD = os.environ.get('RENDER_DIR', 'd29'); os.makedirs(os.path.join(HERE, '..', 'renders', OUTD), exist_ok=True)
for n in which:
    y, fs, art = LP.render_ours(*L[n]); x = np.asarray(y, float)
    wavfile.write(os.path.join(HERE, '..', 'renders', OUTD, '%s_%s.wav' % (n, tag)), int(fs), (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
