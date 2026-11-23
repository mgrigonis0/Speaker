"""d39: the sung h in NUS-48E (sung files, phone labels): how loud the h is next to its vowel, where its noise peaks, and
the strongest single excitation at the voicing onset against the following glottal pulses (the 'click' measure).
python3 d39_hsing.py  -> research/runs/d39/hsing.txt"""
import os, glob, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, lfilter
from scipy.linalg import solve_toeplitz
D = '/home/claude/data'; OUT = os.path.join(os.path.dirname(__file__), '..', 'research', 'runs', 'd39', 'hsing.txt')
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
def rms_db(x): return 10 * np.log10(np.mean(x ** 2) + 1e-14)
def lpc_resid(x, order=24):
    r = np.correlate(x, x, 'full')[len(x) - 1:len(x) + order]; r[0] *= 1.0001
    a = solve_toeplitz(r[:order], -r[1:order + 1]); return lfilter(np.r_[1, a], 1, x)
def measure(x, fs, h0, h1, v0, v1, prev):
    w = int(0.005 * fs)
    seg = x[int(h0 * fs):int(min(h1 + 0.015, v1) * fs)]
    vm = x[int((v0 + 0.25 * (v1 - v0)) * fs):int((v0 + 0.75 * (v1 - v0)) * fs)]
    if len(seg) < 2 * w or len(vm) < 4 * w: return None
    env = np.array([rms_db(seg[i:i + w]) for i in range(0, len(seg) - w, w)])
    vlev = np.median([rms_db(vm[i:i + w]) for i in range(0, len(vm) - w, w)])
    hb = butter(4, 1500, 'hp', fs=fs, output='sos'); xh = sosfiltfilt(hb, x)
    sh = xh[int(h0 * fs):int(h1 * fs)]; vh = xh[int((v0 + 0.25 * (v1 - v0)) * fs):int((v0 + 0.75 * (v1 - v0)) * fs)]
    # the click measure: residual peak in the 30 ms around the h->vowel boundary vs the 75th pct of 3 ms residual peaks
    # in the vowel's middle (same fs, same LPC order per 25 ms frame)
    def peaks(a, b):
        s = x[int(a * fs):int(b * fs)]; e = np.abs(lpc_resid(s * np.hanning(len(s)) if False else s)); q = int(0.003 * fs)
        return np.array([e[i:i + q].max() for i in range(0, len(e) - q, q)])
    pb = peaks(max(h0, h1 - 0.02), h1 + 0.02); pv = peaks(v0 + 0.25 * (v1 - v0), v0 + 0.75 * (v1 - v0))
    q4 = [rms_db(sh[int(j * len(sh) / 4):int((j + 1) * len(sh) / 4)]) - rms_db(vh) for j in range(4)]
    bb = rms_db(x[int(h0 * fs):int(h1 * fs)]) - rms_db(vm)
    vtilt = rms_db(vh) - rms_db(vm)
    return dict(bb=bb, vtilt=vtilt, q1=q4[0], q2=q4[1], q3=q4[2], q4=q4[3], dur=h1 - h0, peak_re_v=env.max() - vlev, peak_at=np.argmax(env) * 0.005 / max(h1 - h0 + 0.015, 1e-3),
                hb_re_v=rms_db(sh) - rms_db(vh), click=pb.max() / np.percentile(pv, 75) if len(pb) and len(pv) else np.nan,
                prev=prev)
rows = []
if __name__ == '__main__':
  for lab in sorted(glob.glob(D + '/nus/*_sing_*.txt')):
      wavp = D + '/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'
      if not os.path.exists(wavp): continue
      fs, x = wavfile.read(wavp); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1); x /= np.abs(x).max() + 1e-9
      P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
      for i in range(1, len(P) - 1):
          a, b, p = P[i]
          if p != 'hh' or P[i + 1][2] not in V: continue
          r = measure(x, fs, a, b, P[i + 1][0], P[i + 1][1], P[i - 1][2])
          if r: r['who'] = os.path.basename(lab)[:4]; rows.append(r)
  with open(OUT, 'w') as f:
      f.write('# d39: sung h before a vowel, NUS-48E sung (n %d)\n' % len(rows))
      for k in ['dur', 'bb', 'vtilt', 'peak_re_v', 'peak_at', 'hb_re_v', 'q1', 'q2', 'q3', 'q4', 'click']:
          v = np.array([r[k] for r in rows], float); v = v[np.isfinite(v)]
          f.write('%-10s median %7.3f  IQR %7.3f .. %7.3f  p90 %7.3f  max %7.3f\n' % (k, np.median(v), *np.percentile(v, [25, 75, 90]), v.max()))
      for pv in ['vowel', 'sil']:
          sel = [r for r in rows if (r['prev'] in V) == (pv == 'vowel') and (pv == 'vowel' or r['prev'] == 'sil')]
          if sel: f.write('after %-5s n %3d  peak_re_v median %.1f  click median %.2f p90 %.2f\n' % (pv, len(sel), np.median([r['peak_re_v'] for r in sel]), np.nanmedian([r['click'] for r in sel]), np.nanpercentile([r['click'] for r in sel], 90)))
  print(open(OUT).read())
