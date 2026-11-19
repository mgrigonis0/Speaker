"""d28: the s before w. Per token: the s's noise centroid (1.5-7.5 kHz; LibriSpeech is 16 kHz) in its first and last
40 ms, and the dip: the lowest 0.3-7.5 kHz level (10 ms frames) from 30 ms before to 30 ms after the s's end, re the s's
middle. Men: s + w words vs s + unrounded vowel words (library). Ours: d28_sw renders. python3 d28_sround.py men | TAG"""
import os, sys, json
import numpy as np
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def cent(x, sr, a, b):
    seg = x[int(a * sr):int(b * sr)]
    if len(seg) < 64: return np.nan
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / sr)
    m = (f >= 1500) & (f <= 7500); return float((S[m] * f[m]).sum() / S[m].sum())


def lvl(x, sr, t, w=0.005):
    seg = x[max(int((t - w) * sr), 0):int((t + w) * sr)]; return 10 * np.log10(np.mean(seg ** 2) + 1e-14)


def meas(x, sr, a, b):
    x = sosfiltfilt(butter(4, [300, min(7500, sr / 2 - 200)], 'bandpass', fs=sr, output='sos'), x)
    c0, c1 = cent(x, sr, a, a + 0.04), cent(x, sr, b - 0.04, b)
    ref = lvl(x, sr, 0.5 * (a + b), 0.02)
    dip = min(lvl(x, sr, t) for t in np.arange(b - 0.03, b + 0.031, 0.005)) - ref
    return dict(c_first=round(c0), c_last=round(c1), drop=round(c0 - c1), dip=round(dip, 1))


def men():
    import refs
    if os.environ.get('REFS_INDEX'): refs.INDEX = os.environ['REFS_INDEX']
    G = {'s+w': (('sweet', 'swim', 'swing', 'sweat', 'swear', 'sway', 'swift', 'swallow', 'sweep', 'swell'), 'w'),
         's+V': (('see', 'sea', 'seem', 'set', 'sat', 'sit', 'said', 'sick', 'seen', 'send'), None)}
    out = {}
    for g, (words, nxt) in G.items():
        for mode in ('spoken', 'sung'):
            R = []
            for w in words:
                for tok in refs.find(w, mode=mode)[:15]:
                    ph = tok['phones']
                    if len(ph) < 2 or ph[0][2] != 's' or (nxt and ph[1][2] != nxt) or (not nxt and ph[1][2] in ('w', 'uw', 'ow', 'ao')): continue
                    if ph[0][1] - ph[0][0] < 0.09: continue
                    try: x, sr, t0 = refs.load(tok, pad=0.1)
                    except Exception: continue
                    R.append(meas(x, sr, ph[0][0] - t0, ph[0][1] - t0))
            if R:
                out['%s_%s' % (g, mode)] = r = {k: float(np.nanmedian([q[k] for q in R])) for k in R[0]}; r['n'] = len(R)
                print(g, mode, r, flush=True)
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd28', 'sround_men.json'), 'w'), indent=1)


def ours(tag):
    from scipy.io import wavfile
    import lines as LN, lyrics as LY, score as SC, v2, d28_sw as D
    res = {}
    for name, (T, N) in (('sells', LN.LINES['sells']), ('sw', D.LINES['sw'])):
        sr, x = wavfile.read(os.path.join(HERE, '..', 'renders', 'd28', '%s_%s.wav' % (name, tag))); x = x.astype(float)
        ev = SC.build(LY.parse(T, N), v2.CPS)['events']
        for i, e in enumerate(ev[:-1]):
            if e[1] != 'S' and e[1] != 's': continue
            nx = ev[i + 1][1] if abs(ev[i + 1][2] - e[3]) < 0.005 else 'V'
            r = meas(x, sr, e[2], e[3]); r['next'] = nx; res['%s_%.2f' % (name, e[2])] = r
            print(tag, name, '%.2f s+%s' % (e[2], nx), r)
    json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd28', 'sround_%s.json' % tag), 'w'), indent=1)


if __name__ == '__main__':
    men() if sys.argv[1] == 'men' else ours(sys.argv[1])
