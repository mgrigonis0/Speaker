"""d107 step 1 trace: why our man's held ee fills the 1-2 kHz valley and is too strong at 0.6-4 kHz (d104; d105 points
1-2). Ours sings a held "see" (and other held vowels) at the real men's pitch; its glottal flow is kept, so the output
splits into source (flow derivative, partial by partial) and tract (output - source). The envelope is read as d105 reads
the real singers (partial levels re the strongest, at k*f0, 1/12 octave), so ours and theirs are measured the same way.
    python3 -I d107_trace.py [BODY=male] [MIDI=55]  -> trace_<body>.npz, printed table"""
import os, sys, json, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
os.chdir(PROTO)
import cfg, voice, score as SC, v2
from d105_analyse import F12
WORDS = {'IY': 'see', 'EH': 'said', 'AA': 'saw', 'OW': 'so', 'UW': 'sue'}
if os.environ.get('D107_WORDS'): WORDS = {k: v for k, v in WORDS.items() if k in os.environ['D107_WORDS'].split(',')}
midi = float(sys.argv[2]) if len(sys.argv) > 2 else 55.0


def harm(y, sr, f0, nh=30):
    """partial levels (dB) of a steady stretch: 4 x 2048-pt frames averaged in power"""
    n = 4096; X = 0
    for k in range(4):
        s = y[k * n // 2:k * n // 2 + n]
        if len(s) < n: break
        X = X + np.abs(np.fft.rfft(s * np.hanning(n))) ** 2
    fx = np.fft.rfftfreq(n, 1 / sr); out = []
    for k in range(1, nh + 1):
        b = int(round(k * f0 / (fx[1]))); w = max(1, int(0.15 * f0 / fx[1]))
        out.append(10 * np.log10(X[max(b - w, 0):b + w + 1].max() + 1e-20) if k * f0 < sr / 2 * 0.95 else np.nan)
    return np.array(out)


def env(h, f0):
    k = np.arange(1, len(h) + 1); ok = ~np.isnan(h); h = h - np.nanmax(h)
    return np.interp(np.log2(F12), np.log2(k[ok] * f0), h[ok], left=np.nan, right=np.nan)


cap = {}
_ear = SC.ear
def ear_cap(*a, **k):
    r = _ear(*a, **k); cap['out'] = r[0]; return r
SC.ear = ear_cap
res = {}
for v, w in WORDS.items():
    y, sr, art, M = voice.sing(w, [(midi, 1.6)])
    y = np.asarray(cap['out'][0], float); ug = np.asarray(cap['out'][1], float); FS = v2.FS
    f0 = 440 * 2 ** ((midi - 69) / 12)
    # the steady middle: 0.6-1.2 s
    ys = y[int(0.6 * sr):int(1.25 * sr)]; us = np.diff(ug[int(0.6 * FS):int(1.25 * FS)]) * FS
    from scipy.signal import resample_poly
    if FS != sr: us = resample_poly(us, sr, int(FS)) if float(FS).is_integer() else np.interp(np.arange(int(len(us) * sr / FS)) / sr, np.arange(len(us)) / FS, us)
    import pitch_ac
    xs, pf = pitch_ac.to_pitch(ys, sr, 0.01, 70, 500); f0m = float(np.median(pf[pf > 0])) if (pf > 0).any() else f0
    ho, hs = harm(ys, sr, f0m), harm(us, sr, f0m)
    res[v] = dict(f0=f0m, out=ho - np.nanmax(ho), src=hs - np.nanmax(hs), tract=(ho - hs) - np.nanmax(ho - hs), env=env(ho, f0m), env_src=env(hs, f0m))
    print(v, 'f0 %.0f' % f0m, flush=True)
pickle.dump(res, open(os.path.join(HERE, 'trace_%s%s.pkl' % (os.environ.get('V2_BODY', 'male'), os.environ.get('D107_TAG', ''))), 'wb'))
