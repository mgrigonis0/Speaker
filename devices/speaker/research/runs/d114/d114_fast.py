"""d114 stage B: the fast forward model and its check against the full engine.
Prediction of a held vowel's partial levels (dB re the strongest):
    level_k = |Ug(k f0)| (the engine's own glottal flow at that pitch) + |H(k f0)| (the tube's closed-glottis transfer:
              v2.impulse, the engine's own tube physics, lips + nostrils outflow) + 20 log10(k f0) (radiation: pressure ~ d/dt)
The engine render adds what the fast model leaves out (the open glottis's loss, source-tract interaction); the
difference per band is the calibration. Done when the difference is within 2 dB at 0.3-4.5 kHz, or the bands where it
is not are named.
    python3 -I d114_fast.py check   -> calib.pkl, calib.txt"""
import os, sys, pickle, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); sys.path.insert(0, os.path.join(HERE, '..', 'd105')); sys.path.insert(0, os.path.join(HERE, '..', 'd107'))
PITCH = {'male': (48, 55, 60), 'female': (55, 60, 64)}
WORDS = {'IY': 'see', 'EH': 'said', 'AA': 'saw', 'OW': 'so', 'UW': 'sue'}
if os.environ.get('D114_WORDS'): WORDS = {k: v for k, v in WORDS.items() if k in os.environ['D114_WORDS'].split(',')}
if os.environ.get('D114_PITCH'): PITCH = {b: tuple(int(p) for p in os.environ['D114_PITCH'].split(',')) for b in ('male', 'female')}
BANDS = [(300, 600), (600, 1000), (1000, 1600), (1600, 2200), (2200, 2800), (2800, 3500), (3500, 4500)]


def transfer(o, fs):
    """|H(f)| in dB from the impulse's outflow"""
    n = 1 << int(np.ceil(np.log2(len(o))))
    H = np.abs(np.fft.rfft(np.asarray(o, float), n)); f = np.fft.rfftfreq(n, 1 / fs)
    return f, 20 * np.log10(H + 1e-20)


def impulse_leak(v2, areas, L, a0):
    """v2.impulse with the glottis held at a fixed area a0 (cm^2; -1 = shut): the engine's folds never shut fully
    (their least area in a held vowel: man 0.015, woman 0.025 cm^2), and that leak couples the trachea"""
    if not hasattr(v2, 'impulse_a0'):
        import inspect
        src = inspect.getsource(v2.impulse).replace('def impulse(areas, L,', 'def impulse_a0(areas, L, a0=-1.0,').replace('a0s = np.full(N, -1.0)', 'a0s = np.full(N, a0)')
        exec(src, v2.__dict__)
    return v2.impulse_a0(np.asarray(areas, float), float(L), a0)


def predict(frames, f0, ug_k, v2, a0=-1.0):
    """partial levels (re the strongest) from the tube's transfer (power mean over the posture frames [(areas, L)])
    and the engine's flow partials ug_k (dB)"""
    P = 0
    for areas, L in frames:
        f, H = transfer(impulse_leak(v2, areas, L, a0), v2.FS); P = P + 10 ** (H / 10)
    H = 10 * np.log10(P / len(frames)); k = np.arange(1, len(ug_k) + 1); fk = k * f0
    lv = ug_k + np.interp(fk, f, H) + 20 * np.log10(fk)
    lv[fk > 0.45 * 44100] = np.nan
    return lv - np.nanmax(lv)


def harm(y, sr, f0, nh=40):
    n = 8192; X = 0
    for s0 in range(0, len(y) - n, n // 2): X = X + np.abs(np.fft.rfft(y[s0:s0 + n] * np.hanning(n))) ** 2
    fx = np.fft.rfftfreq(n, 1 / sr); out = []
    for k in range(1, nh + 1):
        b = int(round(k * f0 / fx[1])); w = max(1, int(0.15 * f0 / fx[1]))
        out.append(10 * np.log10(X[max(b - w, 0):b + w + 1].max() + 1e-30) if k * f0 < 0.45 * sr else np.nan)
    return np.array(out)


def check():
    os.chdir(PROTO)
    import cfg, voice, score as SC, v2
    import pitch_ac
    from scipy.signal import resample_poly
    cap = {}
    _ear = SC.ear
    def ear_cap(*a, **k):
        r = _ear(*a, **k); cap['out'] = r[0]; return r
    SC.ear = ear_cap
    body = os.environ.get('V2_BODY', 'male'); rows = []
    for m in PITCH[body]:
        for v, w in WORDS.items():
            y, sr, art, M = voice.sing(w, [(m, 1.6)])
            y = np.asarray(cap['out'][0], float); ug = np.asarray(cap['out'][1], float); FS = v2.FS
            ys = y[int(0.6 * sr):int(1.25 * sr)]
            xs, pf = pitch_ac.to_pitch(ys, sr, 0.01, 60, 1000); f0 = float(np.median(pf[pf > 0]))
            us = ug[int(0.6 * FS):int(1.25 * FS)]
            us = resample_poly(us, sr, int(FS)) if int(FS) != sr else us
            meas = harm(ys, sr, f0); ugk = harm(us - us.mean(), sr, f0)
            ag = np.asarray(cap['out'][2], float)[int(0.6 * FS):int(1.25 * FS)]; a0 = float(np.percentile(ag, 5))
            Aa = np.asarray(art['areas']); La = np.asarray(art['lens'])
            frames = [(Aa[int(t * v2.CPS)], float(La[int(t * v2.CPS)])) for t in np.arange(0.6, 1.26, 0.13)]
            meas = meas - np.nanmax(meas)
            pred = predict(frames, f0, ugk, v2, a0 if os.environ.get('D114_LEAK', '1') == '1' else -1.0)
            rows.append(dict(body=body, vowel=v, midi=m, f0=f0, meas=meas, pred=pred, frames=frames, a0=a0, ugk=ugk))
            fk = f0 * np.arange(1, len(meas) + 1); d = meas - pred
            print(body, v, m, 'f0 %.0f a0 %.3f' % (f0, a0), 'meas-pred by band', ' '.join('%+.1f' % np.nanmedian(d[(fk >= a) & (fk < b)]) for a, b in BANDS), flush=True)
    pickle.dump(rows, open('/home/claude/data/d114/calib_%s%s.pkl' % (body, os.environ.get('D114_TAG', '')), 'wb'))


if __name__ == '__main__':
    check()
