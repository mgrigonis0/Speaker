"""d91b: the release of b / d in boat, down, but, dream: spectral centroid (1-10 kHz) and level re the next vowel of the
first 15 ms after the release. Women (VocalSet 1-9, straight): the release = the steepest rise of the 1-10 kHz band level
within 0.12 s before to 0.05 s after the syllable's note start. Ours (V2_BODY=female, the same notes): the plan's release.
    python3 -I d91_burst.py women | ours"""
import os, sys, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'd89')); sys.path.insert(0, os.path.join(HERE, '..', 'd90'))
import d89_bench as B, d90_words as W
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
SY = ('boat', 'down', 'but', 'dream')
BANDS = [(500, 1500), (1500, 2500), (2500, 3500), (3500, 5000), (5000, 7000), (7000, 10000)]
def feat(x, sr, t):
    i = int(t * sr); seg = x[i:i + int(0.015 * sr)] * np.hanning(int(0.015 * sr))
    v = x[i + int(0.06 * sr):i + int(0.09 * sr)]
    F = np.fft.rfft(seg, 2048); f = np.fft.rfftfreq(2048, 1 / sr); P = np.abs(F) ** 2; m = (f > 1000) & (f < 10000)
    ev = (v ** 2).mean() * len(seg) * 1.0 + 1e-20
    bands = [float(10 * np.log10(P[(f >= lo) & (f < hi)].sum() / (np.abs(np.fft.rfft(v[:len(seg)] * np.hanning(len(seg)), 2048)) ** 2).sum() + 1e-20)) for lo, hi in BANDS]
    return [float((f[m] * P[m]).sum() / P[m].sum()), float(10 * np.log10((seg ** 2).mean() / ((v ** 2).mean() + 1e-20) + 1e-20))] + bands
def onset(x, sr, a, b):
    hb = sosfiltfilt(butter(4, [1000, 10000], 'band', fs=sr, output='sos'), x)
    h = int(0.002 * sr); e = np.array([10 * np.log10((hb[j:j + h] ** 2).mean() + 1e-20) for j in range(int(a * sr), int(b * sr), h)])
    return a + (np.argmax(np.diff(e)) + 1) * 0.002
DET = os.environ.get('D91_DET', '1') == '1'   # the women's detector on ours too (the plan's hold end can precede the opening)
SH = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
res = {}
if __name__ != '__main__':
    pass
elif sys.argv[1] == 'women':
    for k in range(1, 10):
        f = glob.glob(os.path.join(W.VS, 'female%d' % k, 'excerpts', 'straight', '*row*'))[0]
        sr, x = wavfile.read(f); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
        for a, b, w in W.spans_of(k):
            if w in SY: res.setdefault(w, []).append(feat(x, sr, onset(x, sr, a - 0.12, a + 0.05)))
else:
    sys.path.insert(0, B.PROTO); os.chdir(B.PROTO)
    import line_probe as LP
    for k in range(1, 10):
        for t0, text, notes in B.phrases(k):
            y, fs, art = LP.render_ours(text, [(m + SH, d) for m, d in notes]); y = np.nan_to_num(np.asarray(y, float))
            sp = W.vowel_spans(art, B.sylls(k, t0)); rel = [e for e in art['events'] if e[1] in ('b', 'd')]
            for a, b, w in sp:
                if w in SY:
                    r = [e[3] for e in rel if abs(e[3] - a) < 0.15]
                    if r: res.setdefault(w, []).append(feat(y, fs, onset(y, fs, r[0] - 0.05, r[0] + 0.06) if DET else r[0]))
for w in (SY if __name__ == '__main__' else ()):
    v = np.array(res.get(w, []))
    if len(v): print(w, 'centroid %.0f Hz, level %+.1f dB re vowel (n=%d)' % (np.median(v[:, 0]), np.median(v[:, 1]), len(v)), 'bands re vowel 0.5-1.5/-2.5/-3.5/-5/-7/-10 kHz:', np.round(np.median(v[:, 2:], 0)).astype(int).tolist())
