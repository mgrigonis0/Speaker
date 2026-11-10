"""S2z: same-pitch vowel change /a/ -> /e/ (D3, 5.7 cmH2O): is the glottal source irregular during the change?
Per cycle of the model's glottal flow (wrapped simulate_bcm_chunk): peak flow and MFDR; cycle-to-cycle variation
(mean |difference| / mean, %) in the change window (0.88-1.12 s) vs the second note (1.3-1.6 s); plus Praat HNR and
the 100 Hz (chunk-rate) level of the radiated sound.
Usage (from prototype/): python3 s2z_change_source.py"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import phys_glottis as G, singer as S
from s2z_change_split import measure, FS
from s2z_wallflow_test import chunk_rate_db
from s2_closing_shape import lp, cycles
orig = G.simulate_bcm_chunk; ug = []


def wrap(*a, **k):
    o = orig(*a, **k); ug.append(np.asarray(o[1]).copy()); return o


G.simulate_bcm_chunk = wrap
y, log = S.sing([(50, 1.0, 'aa'), (50, 1.0, 'ey')], P0=5.7)
u = np.concatenate(ug); fs = G.FS_INT
ul = lp(u, 4000.0); T0 = fs / 146.8                 # D3; cycles bounded by flow minima near each period
b = [int(np.argmin(ul[int(0.3 * fs):int(0.3 * fs + T0)])) + int(0.3 * fs)]
while b[-1] + 1.3 * T0 < len(ul):
    j0 = b[-1] + int(0.8 * T0); j1 = b[-1] + int(1.2 * T0); b.append(j0 + int(np.argmin(ul[j0:j1])))
pk = []; md = []; tc = []
for i0, i1 in zip(b[:-1], b[1:]):
    pk.append(ul[i0:i1].max() - ul[i0:i1].min()); md.append(-np.diff(ul[i0:i1]).min() * fs); tc.append(i0 / fs)
pk, md, tc = map(np.array, (pk, md, tc))
def var(x, a, c):
    s = (tc >= a) & (tc < c); v = x[s]; return round(float(np.mean(np.abs(np.diff(v))) / np.mean(v) * 100), 2)
m = measure(y)
R = dict(radiated=m, hz100_change=round(chunk_rate_db(y, 0.88, 1.12), 1), hz100_note=round(chunk_rate_db(y, 1.3, 1.6), 1),
         peak_var_change=var(pk, 0.88, 1.12), peak_var_note=var(pk, 1.3, 1.6), mfdr_var_change=var(md, 0.88, 1.12), mfdr_var_note=var(md, 1.3, 1.6))
print(R)
json.dump(R, open('../renders/s2z_change_source.json', 'w'), indent=1)
S.save(y, '/tmp/change_fixed.wav')
