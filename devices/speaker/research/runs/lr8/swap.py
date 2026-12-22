"""lr8: the swap test. Splits a real man's Row line and ours (same note pitches and note starts, lr1 prep) into layers with WORLD
(44.1 kHz, 5 ms) and swaps them one at a time, on the real take's timeline.
    python3 swap.py SINGER   (needs data/lr/SINGER.pkl, data/lr8/SINGER_{ours,direct}.wav)
Layers
  performance  the f0 contour (voicing gaps filled) and the slow level (the frame level's difference, 100 ms Hann)
  timbre       the spectral envelope at our slow level (so it carries the consonants' fast level changes too)
  breath       the aperiodicity and which frames are voiced
Extra: timbre in the held vowels only (vowel minus 50 ms at each edge) / everywhere else (consonants and joins)."""
import os, sys, json, pickle
import numpy as np, pyworld as pw
from scipy.io import wavfile
from scipy.signal import resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
D = '/home/claude/data/lr8/'; FS = 44100; HOP = 0.005; VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())


def smooth(x, s):
    n = int(round(s / HOP)) | 1; w = np.hanning(n + 2)[1:-1]; w /= w.sum()
    return np.convolve(np.pad(x, n // 2, 'edge'), w, 'valid')


def world(y):
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=600, frame_period=1000 * HOP); f0 = pw.stonemask(y, f0, t, FS)
    sp = pw.cheaptrick(y, f0, t, FS); ap = pw.d4c(y, f0, t, FS); v = f0 > 0
    lf = np.interp(t, t[v], np.log(f0[v])); return dict(t=t, v=v, lf=lf, le=np.log(sp + 1e-14), ap=ap)


def phones(y, text):
    import re; from align_local import AL; import lyrics as LY
    y16 = resample_poly(y, 160, 441); ph = [re.sub(r'\d', '', p) for w in text.split() for p in LY.pron(w)]
    return AL.align(y16, ph)


def level(le): return 10 * np.log10(np.exp(le).sum(1) + 1e-14)


def warp(R, O, pr, po):
    """real time -> our time: the phones' starts as anchors, then a DTW kept within 60 ms of them, smoothed"""
    ar = np.r_[0, [p[1] for p in pr], pr[-1][2], R['t'][-1]]; ao = np.r_[0, [p[1] for p in po], po[-1][2], O['t'][-1]]
    k = np.r_[True, np.diff(ar) > 0]; base = np.interp(R['t'], ar[k], np.maximum.accumulate(ao[k]))
    def feat(W):
        c = pw.code_spectral_envelope(np.exp(W['le']), FS, 24)[:, :]; c = np.r_['1', 0.5 * c[:, :1], c[:, 1:]]; return (c - c.mean(0)) / c.std()
    A, B = feat(R), feat(O); w = 12; off = np.arange(-w, w + 1); n = len(A); cost = np.full((n, 2 * w + 1), 1e9)
    for i in range(n):
        j = np.round(base[i] / HOP).astype(int) + off; ok = (j >= 0) & (j < len(B)); cost[i, ok] = ((A[i] - B[j[ok]]) ** 2).mean(1)
    cost += 0.002 * off ** 2; C = cost.copy(); bk = np.zeros_like(C, int)
    pen = 0.3 * np.abs(off[:, None] - off[None, :])                       # the offset moves slowly
    for i in range(1, n):
        m = C[i - 1][None, :] + pen; bk[i] = m.argmin(1); C[i] += m.min(1)
    p = np.zeros(n, int); p[-1] = C[-1].argmin()
    for i in range(n - 1, 0, -1): p[i - 1] = bk[i][p[i]]
    tm = np.maximum.accumulate(base + smooth(off[p] * HOP, 0.05)); return np.clip(tm, 0, O['t'][-1]), base


def at(X, tm):
    q = tm / HOP; i = np.clip(np.floor(q).astype(int), 0, len(X) - 2); a = np.clip(q - i, 0, 1)
    a = a if X.ndim == 1 else a[:, None]; return (1 - a) * X[i] + a * X[i + 1]


def main(s):
    P = pickle.load(open('/home/claude/data/lr/%s.pkl' % s, 'rb')); d = json.load(open('/home/claude/data/d105/vs_%s_straight.json' % s))
    sr, x = wavfile.read(d['take']['f']); x = x.astype(float); x /= np.abs(x).max()
    ph = [q for q in d['phrases'][0]['ph'] if q[1] < 9]; a = max(0, ph[0][2] - 0.25); b = P['y'].shape[0] / 24000 + max(0, ph[0][2] - 0.3)
    yr = x[int(a * FS):int(b * FS)].copy(); n = int(0.03 * FS); yr[-n:] *= np.linspace(1, 0, n)
    _, yo = wavfile.read(D + s + '_ours.wav'); yo = yo.astype(float) / 32768; yo = np.r_[np.zeros(int(0.2 * FS)), yo]
    R, O = world(yr), world(yo); pr, po = phones(yr, P['text']), phones(yo, P['text'])
    tm, base = warp(R, O, pr, po); T = R['t']
    o = dict(le=at(O['le'], tm), lf=at(O['lf'], tm), ap=at(O['ap'], tm), v=O['v'][np.clip(np.round(tm / HOP).astype(int), 0, len(O['v']) - 1)])
    lr, lo = level(R['le']), level(o['le']); lr -= np.percentile(lr, 90); g0 = np.percentile(lo, 90); lo -= g0
    o['le'] -= g0 * np.log(10) / 10; r = dict(R, le=R['le'] - np.percentile(level(R['le']), 90) * np.log(10) / 10)
    slow = smooth(np.where((lr > -35) & (lo > -35), lr - lo, np.nan_to_num(np.interp(T, T[(lr > -35) & (lo > -35)], (lr - lo)[(lr > -35) & (lo > -35)]))), 0.10)
    up = (slow * np.log(10) / 10)[:, None]; real_env = r['le'] - up                      # the real envelope at our slow level
    held = np.zeros(len(T))
    for p, t0, t1, _ in pr:
        if p in VOW:
            e = min(0.05, 0.3 * (t1 - t0)); held[(T >= t0 + e) & (T < t1 - e)] = 1
    held = np.clip(smooth(held, 0.03), 0, 1)[:, None]
    V = {'1_today': (o['lf'], o['le'], o), '2_performance': (R['lf'], o['le'] + up, o), '3_timbre': (o['lf'], real_env, o),
         '4_breath': (o['lf'], o['le'], R), '5_real': (R['lf'], r['le'], R),
         '6_vowels': (o['lf'], held * real_env + (1 - held) * o['le'], o), '7_consonants': (o['lf'], (1 - held) * real_env + held * o['le'], o)}
    def loud(y):                                                                          # RMS of the louder half, 20 ms frames
        m = int(.02 * FS); e = (y[:len(y) // m * m].reshape(-1, m) ** 2).mean(1); return np.sqrt(np.sort(e)[len(e) // 2:].mean())
    end = T[np.where(lr > -20)[0][-1]]; fade = lambda y: y * np.clip((end + 0.08 - np.arange(len(y)) / FS) / 0.08, 0, 1)   # one common ending: past it the real take is room noise
    out = {}
    for k, (lf, le, br) in V.items():
        f0 = np.where(br['v'], np.exp(lf), 0.0)
        out[k] = pw.synthesize(f0.copy(order='C'), np.exp(le).copy(order='C'), np.clip(br['ap'], 1e-3, 1 - 1e-3).copy(order='C'), FS, 1000 * HOP); out[k] = fade(out[k])
    _, yd = wavfile.read(D + s + '_direct.wav'); out['8_direct'] = np.r_[np.zeros(int(0.2 * FS)), yd.astype(float) / 32768]; out['8_direct'] = fade(out['8_direct'])
    g = {k: 0.1 / loud(y) for k, y in out.items()}; pk = max(np.abs(y * g[k]).max() for k, y in out.items()); c = min(1, 0.95 / pk)
    for k, y in out.items(): wavfile.write(D + '%s_%s.wav' % (s, k), FS, (y * g[k] * c * 32767).astype(np.int16))
    rel = lambda A, B: float(np.median(np.sqrt((((A - A.mean(1, keepdims=True)) - (B - B.mean(1, keepdims=True)))[lr > -30, 4:230] ** 2).mean(1))) * 10 / np.log(10))
    print(s, 'length %.2f s, ours %.2f s' % (T[-1], O['t'][-1]), '| warp off the phones, ms: median %.0f max %.0f' % (np.median(np.abs(tm - base)) * 1e3, np.abs(tm - base).max() * 1e3),
          '| envelope distance dB: by phones %.1f, warped %.1f' % (rel(at(O['le'], base), R['le']), rel(o['le'], R['le'])),
          '| slow level diff dB: sd %.1f' % slow[lr > -30].std(), '| voicing agrees %.2f' % (o['v'] == R['v'])[lr > -30].mean(), '| held share %.2f' % held.mean())
    pickle.dump(dict(T=T, tm=tm, base=base, pr=pr, po=po, R={k: R[k] for k in ('v', 'lf')}, o={k: o[k] for k in ('v', 'lf')}, lr=lr, lo=lo, slow=slow, held=held), open(D + s + '_dbg.pkl', 'wb'))


if __name__ == '__main__': main(sys.argv[1])
