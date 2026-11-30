"""d60: the fine trace of a render (user rule 2026-11-30: trace the actual render, at the solver's own resolution). The
line is sung as the suite sings it, with the solver's trace on (v2.TRACE): per sample the narrowest area and its cell,
the glottal area and flow, subglottal pressure; the plan's velum and lip opening (interpolated); the sound's 2-8 kHz
and 0.1-1 kHz levels. Printed in STEP ms rows over a time window, with the phone at each row.
    python3 d60_trace.py LINE T0 T1 [STEP_MS]        (a suite line, e.g. m5 0.2 1.5 5)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SUITE_SET', '3')
import v2, voice, score as SC, lyrics as LY, asr_suite as AS, d44_corpus as C
from scipy.signal import butter, sosfiltfilt
ln, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); step = float(sys.argv[4]) / 1000 if len(sys.argv) > 4 else 0.005
text, notes = AS.SUITE[ln]
v2.TRACE = 1
y, sr, art, M = voice.sing(text, notes)
tr = v2.LAST_TRACE; y = np.asarray(y, float)
off = len(y) - int(round(len(tr) * sr / v2.FS))            # a prepended inhale, if any
y = y[max(off, 0):]
n_, vt, ev, T = SC.timeline(LY.parse(text, notes)); ph = C.plan_phones(vt, ev, T)
cps = v2.CPS; tt = np.arange(len(art['vp'])) / cps
lips = np.asarray(art['aopen'])[:, -1]
hb = sosfiltfilt(butter(4, [2000, 8000], 'band', fs=sr, output='sos'), y)
lb = sosfiltfilt(butter(4, [100, 1000], 'band', fs=sr, output='sos'), y)
lev = lambda x, a: 10 * np.log10(np.mean(x[int(a * sr):int((a + step) * sr)] ** 2) + 1e-14)
lab = lambda t: next((p[2] for p in ph if p[0] <= t < p[1]), '')
print('%-6s %-4s %8s %4s %7s %7s %7s %7s %7s %6s %6s' % ('t', 'ph', 'minA', 'cell', 'lips', 'velum', 'glotA', 'Ug', 'Ps', '2-8k', '.1-1k'))
for t in np.arange(t0, t1, step):
    a, b = int(t * v2.FS), int((t + step) * v2.FS)
    if b > len(tr): break
    seg = tr[a:b]; k = int(np.argmin(seg[:, 0]))
    print('%-6.3f %-4s %8.4f %4d %7.3f %7.3f %7.4f %7.1f %7.0f %6.1f %6.1f' % (
        t, lab(t), seg[k, 0], int(seg[k, 9]), np.interp(t, tt, lips), np.interp(t, tt, art['vp']),
        float(np.mean(seg[:, 10])) if seg.shape[1] > 10 else np.nan, float(np.mean(seg[:, 8])), float(np.mean(seg[:, 6])),
        lev(hb, t), lev(lb, t)))
