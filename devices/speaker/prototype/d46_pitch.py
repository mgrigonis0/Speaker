"""d46: how well a voice holds its notes, singers vs ours. For every sung vowel >= 0.3 s: the pitch (Praat cc, 5 ms) in
cents re the vowel's own median over its middle 50 % (so a missing / shifted score does not matter), then:
  start   median cents over the first 50 ms of the voiced part (the attack)
  settle  time from the voiced start until the pitch stays within +-30 c of the median for 50 ms (s)
  hold    share of the vowel's second half within +-30 c (vibrato counts against it: compare like with like)
  wob     sd of the pitch after removing a 5-9 Hz vibrato band and a 2nd-order trend over the middle 50 % (cents)
  vib     vibrato extent in the middle (cents, sqrt 2 x sd of the 4-8 Hz band)
    python3 d46_pitch.py nus gt ours:TAG [ours:TAG2 ...]"""
import os, sys, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parselmouth
from scipy.signal import butter, sosfiltfilt
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())


def one(u):
    x, sr = u['load'](); x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9)
    pt = parselmouth.Sound(x, sr).to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=900)
    ts = np.array(pt.xs()); f = pt.selected_array['frequency']; out = []
    for a, b, p in u['phones']:
        if p not in V or b - a < 0.3: continue
        m = (ts >= a) & (ts <= b) & (f > 0)
        if m.sum() < 40: continue
        t = ts[m]; c = 1200 * np.log2(f[m]); d = b - a
        mid = (t >= a + 0.25 * d) & (t <= b - 0.25 * d)
        if mid.sum() < 20: continue
        c = c - np.median(c[mid])
        start = float(np.median(c[t < t[0] + 0.05]))
        ok = np.abs(c) < 30; settle = np.nan
        for j in range(len(ok) - 10):
            if ok[j:j + 10].all(): settle = float(t[j] - t[0]); break
        hold = float(np.mean(ok[t >= a + 0.5 * d]))
        cm = c[mid]; tm = t[mid]
        if len(cm) >= 40:
            sos_v = butter(2, [4.0, 8.0], 'bandpass', fs=200, output='sos')
            vb = sosfiltfilt(sos_v, cm - cm.mean()); vib = float(np.sqrt(2) * np.std(vb))
            r = cm - np.polyval(np.polyfit(tm, cm, 2), tm) - vb; wob = float(np.std(r))
        else: vib = wob = np.nan
        out.append(dict(singer=u['singer'], ph=p, dur=d, start=start, settle=settle, hold=hold, wob=wob, vib=vib))
    return out


if __name__ == '__main__':
    import pandas as pd, d44_corpus as C
    rows = []
    for src in sys.argv[1:]:
        for u in C.utterances(src):
            if u['sex'] != 'M' or u['mode'] != 'sung': continue
            try: rows += [dict(r, src=src) for r in one(u)]
            except Exception: pass
    d = pd.DataFrame(rows)
    g = d.groupby(['src', 'singer'])[['start', 'settle', 'hold', 'wob', 'vib']].median()
    s = d.groupby('src').agg(n=('start', 'size'), start=('start', 'median'), start_abs=('start', lambda v: np.median(np.abs(v))),
                             far=('start', lambda v: np.mean(np.abs(v) > 100)), settle=('settle', 'median'), hold=('hold', 'median'),
                             wob=('wob', 'median'), vib=('vib', 'median'))
    print(s.round(3).to_string())
    print(g.round(2).to_string())
    d.to_parquet(os.path.join(HERE, '..', 'research', 'runs', 'd46', 'pitch_%s.parquet' % '_'.join(a.replace(':', '-') for a in sys.argv[1:])[:80]))
