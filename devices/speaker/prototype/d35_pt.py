"""d35: one glottal cycle of a held "ma" at D3: flow, its declination (MFDR), glottal area, Ps / Pt at the glottis.
Prints a cycle at 0.1 ms resolution and the summary. python3 d35_pt.py [word] [midi]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cfg, lyrics as LY, score as SC, v2
v2.TRACE = 1
w = sys.argv[1] if len(sys.argv) > 1 else 'ma'; p = int(sys.argv[2]) if len(sys.argv) > 2 else 50
art = SC.build(LY.parse(w, [(p, 1.0)]), v2.CPS); nf = len(art['lens']); cps = v2.CPS; N = int(nf / cps * v2.FS)
f0 = np.full(nf, 440 * 2 ** ((p - 69) / 12)); Pl = SC.breath(f0, cps, N)
y, ug, ag = v2.synth(np.asarray(art['aopen']), np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']),
                     SC.pitch_command(f0, np.asarray(art['aopen']), art['lens'], cps), Pl)
tr = np.asarray(v2.LAST_TRACE); fs_in = len(tr) / (len(y) / 44100.0)
s = slice(int(0.6 * fs_in), int(0.8 * fs_in)); Ps, Pt, u = tr[s, 6], tr[s, 7], tr[s, 8]
du = np.diff(u) * fs_in
import parselmouth
yy = np.nan_to_num(np.asarray(y, float))[int(0.5 * 44100):int(0.9 * 44100)]
hnr = parselmouth.praat.call(parselmouth.Sound(yy, 44100).to_harmonicity_cc(minimum_pitch=75), 'Get mean', 0, 0)
oq = np.mean(u > u.min() + 0.05 * (u.max() - u.min()))
# one cycle around the last flow peak: opening (5 % -> peak) and closing (peak -> 5 %) times
thr = u.min() + 0.05 * (u.max() - u.min()); ip = len(u) - 1 - int(np.argmax(u[::-1][:int(fs_in / 140)]))
a_ = ip
while a_ > 0 and u[a_] > thr: a_ -= 1
b_ = ip
while b_ < len(u) - 1 and u[b_] > thr: b_ += 1
T0 = fs_in / (np.interp(0.7, [0, 1], [0, 1]) * 0 + 1) if False else None
print('OQ %.2f SQ %.2f ClQ %.2f' % (oq, (ip - a_) / max(b_ - ip, 1), (b_ - ip) / (b_ - a_) * oq), end=' | ')
print('HNR %.1f dB, AC flow %.0f, DC (min) flow %.0f cm3/s, MFDR / AC %.0f /s' % (hnr, u.max() - u.min(), u.min(), -du.min() / max(u.max() - u.min(), 1)))
print('%s midi %d: internal rate %.0f Hz | Pl %.1f cmH2O | Ps mean %.1f p-p %.1f | Pt mean %.2f p-p %.1f cmH2O | flow max %.0f min %.0f cm3/s | MFDR %.0f L/s2'
      % (w, p, fs_in, np.median(Pl) / 980, Ps.mean() / 980, np.ptp(Ps) / 980, Pt.mean() / 980, np.ptp(Pt) / 980, u.max(), u.min(), -du.min() / 1000))
if '-v' in sys.argv:
    k = int(np.argmin(du)); a = max(0, k - int(0.002 * fs_in)); b = k + int(0.003 * fs_in)
    for i in range(a, b, max(1, int(fs_in / 10000))):
        print('  t %+.2f ms  u %6.1f  Ps %6.2f  Pt %6.2f cmH2O' % ((i - k) / fs_in * 1000, u[i], Ps[i] / 980, Pt[i] / 980))
