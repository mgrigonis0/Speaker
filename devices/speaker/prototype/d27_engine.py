"""D27: vowel targets through the engine. The fit's formant model (g_vowels.formants: rigid lossless-ish tube) is not the
engine (yielding walls, the glottis's open phase, radiation, nasal leak); the men's measured formants contain all of
those. So each target is rendered by the engine as a held vowel (D3, 1.0 s; diphthongs measured at 25 / 90 %), its
F1-F3 measured like the men's (Burg, 5 kHz), and the fit target is moved by the ratio men / rendered; refit with the same
lip targets (d27_fit). One pass.
  [switches] python3 d27_engine.py measure KEYS...   -> runs/d27/engine_<VSET>.json (append)
  python3 d27_engine.py refit KEYS...                -> renders/g_vowels_low2.json (+ SPEAKER_VSET=low2)"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUTD = os.path.join(HERE, '..', 'research', 'runs', 'd27')
MONO = {'aa': 'AA', 'ae': 'AE', 'ah': 'AH', 'aw': 'AO', 'eh': 'EH', 'ih': 'IH', 'ii': 'IY', 'uh': 'UH', 'uu': 'UW', 'ax': 'AX'}
DIPH = {'OW': ('ow0', 'ow1'), 'EY': ('ey', 'ey1'), 'AY': ('ay0', 'ay1'), 'OY': ('oy0', 'oy1'), 'AW': ('aw0', 'aw1')}


def render_vowel(ph):
    import score as SC, v2, line_probe as LP
    import lyrics as LY
    sy = [(50, 1.0, [], [ph], [])]
    orig = LY.parse
    LY.parse = lambda text, notes: sy
    try:
        y, fs, art = LP.render_ours('x', [(50, 1.0)])
    finally:
        LY.parse = orig
    x = np.asarray(y, float); sr = int(fs)
    vt = [t for t, v in art['vt']] if 'vt' in art else None
    return x, sr


def formants(x, sr, q):
    s = parselmouth.Sound(x, sr); F = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    I = s.to_intensity(minimum_pitch=75, time_step=0.005); t = np.arange(0, len(x) / sr, 0.005)
    v = np.nan_to_num(np.array([I.get_value(u) or -300 for u in t], float), nan=-300.0); on = t[v > v.max() - 20]
    a, b = on[0] + 0.05, on[-1] - 0.05
    tq = a + q * (b - a)
    return [float(np.nanmedian([F.get_value_at_time(k, tq + d) for d in (-0.01, 0, 0.01)])) for k in (1, 2, 3)]


def measure(keys):
    vs = os.environ.get('SPEAKER_VSET', ''); fn = os.path.join(OUTD, 'engine_%s.json' % vs)
    R = json.load(open(fn)) if os.path.exists(fn) else {}
    for k in keys:
        if k in MONO:
            x, sr = render_vowel(MONO[k]); R[k] = formants(x, sr, 0.5)
        else:
            x, sr = render_vowel(k); a, b = DIPH[k]; R[a] = formants(x, sr, 0.25); R[b] = formants(x, sr, 0.9)
        json.dump(R, open(fn, 'w'), indent=1)
        print(k, {q: np.round(R[q]).tolist() for q in ([k] if k in MONO else DIPH[k])}, flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'measure':
        measure(sys.argv[2:])
