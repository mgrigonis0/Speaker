"""d114 stage C: does one shared number lift the man's 2.2-2.8 kHz in every vowel? With the stage D postures
(fit_male.json), the fast model's bands under: the glottal leak (as calibrated / half / shut), the epilarynx (V2_EPI_A),
the lower-pharynx length is not a free number in the fitter (anatomy), so only these. Prints the 2.2-2.8 kHz (and all)
band change per vowel re today's settings.
    V2_BODY=male python3 -I d114_shared.py"""
import os, sys, json, importlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d114_fit as FT
fits = json.load(open(os.path.join(HERE, 'fit_%s.json' % FT.BODY)))
def table(tag):
    rows = {}
    for k, r in fits.items():
        b = FT.bands(np.array(r['x']), [tuple(c) for c in r['cells']], FT.CELLS[k][2]); rows[k] = b.mean(0)
    return rows
base = table('today'); A0 = FT.A0
print('band', ' '.join('%d-%d' % b for b in FT.FA.BANDS))
for lab, a0 in (('leak half', 0.5 * A0), ('leak shut', -1.0), ('leak double', 2 * A0)):
    FT.A0 = a0; t = table(lab)
    for k in fits: print('%-12s %-5s %s' % (lab, k, ' '.join('%+6.1f' % z for z in t[k] - base[k])))
FT.A0 = A0
for k, r in fits.items():
    real = np.mean(np.array(r['real']), 0); print('%-12s %-5s %s' % ('real - fit', k, ' '.join('%+6.1f' % z for z in real - base[k])))
