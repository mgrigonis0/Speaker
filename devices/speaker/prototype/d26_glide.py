"""D26: w and r — at the glide's deepest point (w: F2 minimum, r: F3 minimum, inside the labelled glide +-20 ms) the
formants and the level re the following vowel's middle. Men: library tokens of w- and r- before a vowel (spoken: libri,
sung: gts). Ours: the 'coat' line ("walk", "road") and other w/r words. python3 d26_glide.py men | TAG"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs
def meas(x, sr, a, b, va, vb, kind):
    s = parselmouth.Sound(x, sr); F = s.to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    I = s.to_intensity(minimum_pitch=75, time_step=0.002)
    t = np.arange(max(a - 0.02, 0.01), b + 0.02, 0.002)
    f = np.array([[F.get_value_at_time(k, u) for k in (1, 2, 3)] for u in t])
    if not np.isfinite(f).all(axis=1).any(): return None
    j = np.nanargmin(f[:, 1] if kind == 'w' else f[:, 2])
    vm = (va + vb) / 2; fv = [F.get_value_at_time(k, vm) for k in (1, 2, 3)]
    return list(f[j]) + fv + [I.get_value(t[j]) - I.get_value(vm)]
def men():
    out = {}
    for g, words in (('w', ('walk', 'way', 'we', 'well', 'with', 'want', 'wine', 'wish', 'will', 'world')),
                     ('r', ('road', 'red', 'row', 'run', 'right', 'room', 'rain', 'ready', 'read', 'river'))):
        for mode in ('spoken', 'sung'):
            R = []
            for w in words:
                for tok in refs.find(w, mode=mode)[:12]:
                    ph = tok['phones']
                    if len(ph) < 2 or ph[0][2] != g: continue
                    try: x, sr, t0 = refs.load(tok)
                    except Exception: continue
                    m = meas(x, sr, ph[0][0] - t0, ph[0][1] - t0, ph[1][0] - t0, ph[1][1] - t0, g)
                    if m: R.append(m + [ph[0][1] - ph[0][0]])
            R = np.array(R, float); md = np.nanmedian(R, 0)
            out['%s_%s' % (g, mode)] = dict(n=len(R), glide=np.round(md[:3]).tolist(), vowel=np.round(md[3:6]).tolist(), level=round(float(md[6]), 1), dur_ms=round(float(md[7]) * 1000))
            print(g, mode, out['%s_%s' % (g, mode)], flush=True)
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd26', 'glide_men.json'), 'w'), indent=1)
LINES = {'coat': ('Take my coat and walk the long road home', [(50, .5), (50, .35), (52, .8), (52, .35), (53, .6), (52, .35), (50, .8), (48, .6), (48, 1.3)]),
         'wr': ('we will row a red wine river', [(50, .6), (52, .5), (53, .7), (52, .35), (50, .6), (48, .7), (50, .5), (48, 1.0)])}
def ours(tag):
    import line_probe as LP
    from scipy.io import wavfile
    for name, (T, N) in LINES.items():
        y, fs, art = LP.render_ours(T, N); x = np.asarray(y, float)
        wavfile.write(os.path.join(HERE, '..', 'renders', 'd26', '%s_%s.wav' % (name, tag)), int(fs), (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
        ev = art['events']
        for i, e in enumerate(ev):
            k, p, a, b = e[:4]
            if p not in ('w', 'r'): continue
            va, vb = b + 0.08, b + 0.16
            m = meas(x, int(fs), a - 0.03, b + 0.03, va, vb, p)
            print('%s %s %s at %.2f s: glide F %s  vowel F %s  level %.1f' % (tag, name, p, a, np.round(m[:3]), np.round(m[3:6]), m[6]))
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd26'), exist_ok=True); os.makedirs(os.path.join(HERE, '..', 'renders', 'd26'), exist_ok=True)
    men() if sys.argv[1] == 'men' else ours(sys.argv[1])
