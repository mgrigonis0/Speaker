"""D24: voice onset time of voiceless stops on the fast bench, ours vs the man's same token: the release = the first 1 ms
step where the 2-8 kHz energy rises 20 dB above the closure's quietest 10 ms (searched from the label's start to 40 ms past
its end); voice onset = the first Praat-voiced 5 ms frame after it. And the aspiration's level: the 0.3-3 kHz energy in
the release-to-voicing interval re the vowel's. python3 d24_vot.py TAG"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, bench as BE
from scipy.signal import butter, sosfiltfilt
def vot(x, sr, a, b, vend, want_rel=False):
    hp = sosfiltfilt(butter(4, [2000, 8000], 'band', fs=sr, output='sos'), x)
    s0, s1 = int(a * sr), int((b + 0.04) * sr); e = np.convolve(hp[s0:s1] ** 2, np.ones(int(0.001 * sr)) / int(0.001 * sr), 'same')
    edb = 10 * np.log10(e + 1e-20); w = int(0.01 * sr)
    floor = min(np.mean(edb[k:k + w]) for k in range(0, max(1, len(edb) - w), w // 2))
    floor = max(floor, edb.max() - 50)        # a digitally silent closure: the floor from the stop's own peak
    k = np.where(edb > floor + 20)[0]
    k = k[k > int(0.02 * sr)] if len(k) else k
    if not len(k): return (np.nan, np.nan, np.nan) if want_rel else (np.nan, np.nan)
    rel = (s0 + k[0]) / sr
    P = parselmouth.Sound(x, sr).to_pitch_ac(time_step=0.002, pitch_floor=60, pitch_ceiling=500)
    t = np.arange(rel, min(vend, rel + 0.2), 0.002); f = np.array([P.get_value_at_time(u) for u in t])
    on = t[np.where(np.isfinite(f))[0][0]] if np.isfinite(f).any() else np.nan
    lp = sosfiltfilt(butter(4, [300, 3000], 'band', fs=sr, output='sos'), x)
    asp = 10 * np.log10(np.mean(lp[int(rel * sr):int(on * sr)] ** 2) + 1e-20) if np.isfinite(on) and on - rel > 0.004 else np.nan
    vv = 10 * np.log10(np.mean(lp[int((on + 0.05) * sr):int((on + 0.08) * sr)] ** 2) + 1e-20) if np.isfinite(on) else np.nan
    return ((on - rel) * 1000, asp - vv, rel) if want_rel else ((on - rel) * 1000, asp - vv)
def main():
  R = {}
  for name, idx in BE.FAST:
      fn = os.path.join(HB.REN, 'hb_%s_p%02d_%s' % (name, idx, sys.argv[1])); J = json.load(open(fn + '.json'))
      seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
      sr, yo = HB.read_wav(fn + '.wav'); _, ym = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (name, idx)))
      for i, (a, b, p) in enumerate(seg[:-1]):
          if p in ('p', 't', 'k') and seg[i + 1][2] in HB.VOWELS:
              R.setdefault(p, []).append((vot(yo, sr, a, b, seg[i + 1][1]), vot(ym, sr, a, b, seg[i + 1][1])))
  for p, L in sorted(R.items()):
      o = np.array([q[0] for q in L]); m = np.array([q[1] for q in L])
      print('%s n %d | VOT ours %s ms  man %s ms | aspiration re vowel (0.3-3 kHz) ours %s dB  man %s dB' %
            (p, len(L), np.round(o[:, 0]).astype(float), np.round(m[:, 0]).astype(float), np.round(o[:, 1], 1), np.round(m[:, 1], 1)))


if __name__ == '__main__':
    main()
