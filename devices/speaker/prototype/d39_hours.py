"""d39: our h measured as d39_hsing measures the singers' (h -> vowel, the vowel = from the h's end to the next consonant
event or the syllable's end). python3 d39_hours.py <render prefix> ... (prefix.npy / .json / .art.pkl from a render)"""
import sys, json, pickle, numpy as np
import d39_hsing as H, parselmouth
def ours(prefix):
    x = np.load(prefix + '.npy'); fs = json.load(open(prefix + '.json'))['fs']; x = x / (np.abs(x).max() + 1e-9)
    art = pickle.load(open(prefix + '.art.pkl', 'rb')); ev = art['events']; out = []
    pt = parselmouth.Sound(x, fs).to_pitch_cc(time_step=0.005, pitch_floor=75, pitch_ceiling=1000); ts = pt.xs(); f0 = pt.selected_array['frequency']
    for i, e in enumerate(ev):
        if e[1] != 'hh': continue
        h0, h1 = e[2], e[3]
        v1 = min([f[2] for f in ev if f[2] > h1 + 0.02] + [h1 + 0.30])
        prev = 'sil' if not any(f[3] > h0 - 0.1 and f[3] <= h0 for f in ev) and h0 < 0.4 else 'x'
        r = H.measure(x, fs, h0, h1, h1, v1, prev)
        if r:
            m = (ts >= h0 + 0.005) & (ts <= h1 - 0.005); r['vsh'] = float(np.mean(f0[m] > 0)) if m.sum() >= 3 else np.nan
            r['t'] = h0; r['prev'] = prev; out.append(r)
    return out
if __name__ == '__main__':
    K = ['vsh', 'dur', 'bb', 'vtilt', 'hb_re_v', 'q1', 'q2', 'q3', 'q4', 'click']
    allr = []
    for p in sys.argv[1:]:
        for r in ours(p):
            allr.append(r); print('%-28s %.2fs ' % (p.split('/')[-1], r['t']) + ' '.join('%s %6.2f' % (k, r[k]) for k in K))
    print('median ' + ' '.join('%s %6.2f' % (k, np.nanmedian([r[k] for r in allr])) for k in K))
    mid = [r for r in allr if r['prev'] != 'sil']
    if mid: print('after a sound: n %d vsh %.2f click %.2f hb_re_v %.1f' % (len(mid), np.nanmedian([r['vsh'] for r in mid]), np.median([r['click'] for r in mid]), np.median([r['hb_re_v'] for r in mid])))
