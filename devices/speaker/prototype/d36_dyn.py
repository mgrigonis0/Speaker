"""d36: loudness shape — within a phrase (sound separated by >= 0.3 s pauses): level slope (dB/s, 50 ms RMS over voiced
frames), level sd around the slope (note-to-note dynamics), and the rise / fall of each note's level inside its voiced
stretch (first 100 ms vs middle; last 100 ms vs middle).  python3 d36_dyn.py refs M|F | wavs DIR M|F"""
import os, sys, glob, json
import numpy as np, soundfile as sf, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d36_moves as MV


def analyse(x, sr, sex):
    f = MV.track(x, sr, sex); hop = int(0.005 * sr); W = int(0.05 * sr)
    e = np.array([20 * np.log10(np.sqrt(np.mean(x[max(0, i * hop - W // 2):i * hop + W // 2] ** 2)) + 1e-9) for i in range(len(f))])
    v = f > 0; out = dict(slope=[], sd=[], rise=[], fall=[])
    # phrases: voiced frames, gaps < 0.3 s joined
    idx = np.where(v)[0]
    if len(idx) == 0: return out
    br = np.where(np.diff(idx) > 60)[0]; starts = np.r_[idx[0], idx[br + 1]]; ends = np.r_[idx[br], idx[-1]]
    for a, b in zip(starts, ends):
        if b - a < 200: continue
        s = np.arange(a, b + 1); s = s[v[s]]; t = s * 0.005; L = e[s]
        p = np.polyfit(t, L, 1); out['slope'].append(p[0]); out['sd'].append(float(np.std(L - np.polyval(p, t))))
    # notes: voiced runs >= 0.35 s
    i = 0
    while i < len(f):
        if v[i]:
            j = i
            while j + 1 < len(f) and v[j + 1]: j += 1
            if j - i >= 70:
                mid = np.median(e[i + (j - i) // 3:j - (j - i) // 3])
                out['rise'].append(float(np.median(e[i:i + 20]) - mid)); out['fall'].append(float(np.median(e[j - 20:j + 1]) - mid))
            i = j + 1
        else: i += 1
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'refs': sex = sys.argv[2]; files = MV.refs_files(sex); label = 'NUS ' + sex
    else: files = sorted(glob.glob(os.path.join(sys.argv[2], '*.wav'))); sex = sys.argv[3]; label = os.path.basename(os.path.normpath(sys.argv[2]))
    R = dict(slope=[], sd=[], rise=[], fall=[])
    for fn in files:
        x, sr = sf.read(fn)
        if x.ndim > 1: x = x.mean(1)
        o = analyse(x, sr, sex)
        for k in R: R[k] += o[k]
    S = {k: float(np.median(R[k])) for k in R}; S.update(n_phr=len(R['slope']), n_notes=len(R['rise']), slope_iqr=float(np.subtract(*np.percentile(R['slope'], [75, 25]))))
    print('%-12s phrases %3d: slope med %+5.1f dB/s (IQR %4.1f)  level sd %4.1f dB | notes %3d: onset %+5.1f dB, end %+5.1f dB re middle'
          % (label, S['n_phr'], S['slope'], S['slope_iqr'], S['sd'], S['n_notes'], S['rise'], S['fall']))
    json.dump(S, open(os.path.join(HERE, '..', 'research', 'runs', 'd36', 'dyn_%s.json' % label.replace(' ', '_')), 'w'), indent=1)
