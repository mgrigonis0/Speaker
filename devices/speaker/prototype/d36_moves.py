"""d36: how the pitch moves between notes and into notes — real singers (NUS songs) vs our line renders.
  move   a note change inside a voiced stretch (median of the 60 ms before vs the 60 ms after differ >= 80 cents)
         t1090  10-90 % transition time, ms            over  overshoot past the new level within 150 ms, cents
         prep   the opposite-direction dip in the 80 ms before the move, cents
  onset  the first 60 ms of a voiced stretch vs its level 100-250 ms in (a scoop: below), cents
    python3 d36_moves.py refs M|F        python3 d36_moves.py wavs DIR M|F"""
import os, sys, json, glob
import numpy as np, parselmouth, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def track(x, sr, sex):
    lo, hi = (70, 600) if sex == 'M' else (120, 1100)
    P = parselmouth.Sound(np.asarray(x, float), sr).to_pitch_ac(time_step=0.005, pitch_floor=lo, pitch_ceiling=hi)
    return P.selected_array['frequency']


def analyse(f):
    moves, onsets = [], []
    i = 0; n = len(f)
    while i < n:
        if f[i] <= 0: i += 1; continue
        j = i
        while j + 1 < n and f[j + 1] > 0: j += 1
        if j - i >= 40:
            c = 1200 * np.log2(f[i:j + 1] / 440.0)
            cs = np.convolve(c, np.ones(3) / 3, mode='same')
            if j - i >= 50:
                lvl = np.median(c[20:50]); onsets.append(float(np.median(c[:12]) - lvl))
            k = 12
            while k < len(c) - 12:
                d = np.median(c[k:k + 12]) - np.median(c[k - 12:k])
                if abs(d) >= 80:
                    # centre on the steepest point nearby
                    w = slice(max(k - 12, 1), min(k + 12, len(c) - 1)); g = np.diff(cs)[w]
                    kc = w.start + int(np.argmax(np.abs(g)) if d > 0 else np.argmax(-g * np.sign(d)))
                    a0, a1 = max(kc - 24, 0), min(kc + 30, len(c))
                    pre = np.median(c[max(kc - 24, 0):max(kc - 8, 1)]); post = np.median(c[min(kc + 10, len(c) - 1):a1])
                    D = post - pre
                    if abs(D) >= 80:
                        seg = (cs[a0:a1] - pre) / D
                        try:
                            t10 = np.where(seg >= 0.1)[0][0]; t90 = np.where(seg >= 0.9)[0][0]
                            t1090 = (t90 - t10) * 5.0 if t90 >= t10 else np.nan
                        except IndexError:
                            t1090 = np.nan
                        aft = (cs[kc:min(kc + 30, len(c))] - post) * np.sign(D)
                        bef = (cs[max(kc - 16, 0):kc] - pre) * -np.sign(D)
                        moves.append(dict(size=float(D), t1090=float(t1090), over=float(max(aft.max(), 0)),
                                          prep=float(max(bef.max(), 0)) if len(bef) else 0.0))
                    k += 30
                else:
                    k += 2
        i = j + 1
    return moves, onsets


def summ(moves, onsets, label):
    M = {k: np.array([m[k] for m in moves], float) for k in moves[0]}
    up = M['size'] > 0
    R = dict(n=len(moves), t1090=float(np.nanmedian(M['t1090'])), t1090_up=float(np.nanmedian(M['t1090'][up])),
             t1090_dn=float(np.nanmedian(M['t1090'][~up])), over=float(np.median(M['over'])),
             over_share=float(np.mean(M['over'] > 20)), prep=float(np.median(M['prep'])),
             prep_share=float(np.mean(M['prep'] > 20)), onset=float(np.median(onsets)), onset_scoop=float(np.mean(np.array(onsets) < -30)),
             n_on=len(onsets))
    print('%-14s moves %3d  10-90 %%: %3.0f ms (up %3.0f, down %3.0f)  overshoot med %3.0f c (>20 c %.2f)  prep med %3.0f c '
          '(>20 c %.2f) | onsets %3d: med %+4.0f c, scoop > 30 c %.2f' % (label, R['n'], R['t1090'], R['t1090_up'], R['t1090_dn'],
          R['over'], R['over_share'], R['prep'], R['prep_share'], R['n_on'], R['onset'], R['onset_scoop']))
    return R


def refs_files(sex):
    idx = json.load(open('/home/claude/data/refs_index.json')); spk = {}
    for lst in idx.values():
        for t in lst:
            if t.get('src') == 'nus': spk[t['speaker']] = t.get('sex')
    files = []
    for fn in sorted(glob.glob('/home/claude/data/nus_wav/*_sing_*.wav')):
        s = os.path.basename(fn).split('_')[0]
        if spk.get(s) == sex: files.append(fn)
    return files


if __name__ == '__main__':
    if sys.argv[1] == 'refs':
        sex = sys.argv[2]; files = refs_files(sex); label = 'NUS ' + sex
    else:
        files = sorted(glob.glob(os.path.join(sys.argv[2], '*.wav'))); sex = sys.argv[3]; label = os.path.basename(os.path.normpath(sys.argv[2]))
    moves, onsets = [], []
    for fn in files:
        x, sr = sf.read(fn)
        if x.ndim > 1: x = x.mean(1)
        m, o = analyse(track(x, sr, sex)); moves += m; onsets += o
    R = summ(moves, onsets, label)
    json.dump(R, open(os.path.join(HERE, '..', 'research', 'runs', 'd36', 'moves_%s.json' % label.replace(' ', '_')), 'w'), indent=1)
