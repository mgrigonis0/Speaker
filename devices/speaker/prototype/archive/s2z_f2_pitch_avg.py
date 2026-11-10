"""S2z: engine /a/ spectrum averaged over pitch (steady sims, CT 0.0-0.6 -> F0 ~105-175 Hz, 5.7 cmH2O, singer
posture), in 150 Hz bands 400-2600 Hz re 80-1000 Hz, vs VocalSet low-note /a/ (F0 100-180). Removes the
harmonic-on-F2 coincidence of a single note. Optional arg: 'nosub' = without the subglottal tract.
Usage (from prototype/): python3 s2z_f2_pitch_avg.py [nosub]"""
import sys, glob, json; sys.path.insert(0, '.')
import numpy as np, parselmouth
import s2_suite as T, phys_glottis as G, singer as S, vt_model as V
from s2z_split_1k2k import rd
E = np.arange(400, 2600, 150)


def spec(x, fs):
    n = 8192; w = np.hanning(n); P = 0
    for i in range(0, len(x) - n, n // 2): P = P + np.abs(np.fft.rfft(x[i:i + n] * w)) ** 2
    return np.fft.rfftfreq(n, 1 / fs), P


def bands_from(f, P):
    ref = P[(f > 80) & (f < 1000)].sum()
    return np.array([10 * np.log10(P[(f >= a) & (f < b)].sum() / ref) for a, b in zip(E[:-1], E[1:])])


def engine(a=None):
    rows = []; f0s = []
    post = dict(S.POSTURE, TA=float(S.ta_of(5.7)))
    for ct in np.linspace(0.0, 0.6, 9):
        n = int(0.8 * T.FS)
        (y, Ug, Ag, Ps, c1, c2), ach = T.sim(5.7 * G.CMH2O * T.ramp(n), float(ct), post, a=a)
        x = G.to44(y[int(0.35 * T.FS):])
        p = parselmouth.Sound(x, 44100).to_pitch(pitch_floor=60, pitch_ceiling=500).selected_array['frequency']
        f0 = float(np.median(p[p > 0])) if (p > 0).any() else np.nan
        if not (100 <= f0 <= 180): continue
        f, P = spec(x, 44100); rows.append(bands_from(f, P)); f0s.append(round(f0, 1))
    return np.array(rows), f0s


def vocalset():
    Vs = []
    for fn in sorted(glob.glob('refs/vocalset/male*/long_tones/straight/*_a.wav')):
        x, fs = rd(fn); p = parselmouth.Sound(x, fs).to_pitch(time_step=0.05, pitch_floor=60, pitch_ceiling=500)
        sel = [t for t, fi in zip(p.xs(), p.selected_array['frequency']) if 100 <= fi <= 180]
        if len(sel) < 10: continue
        f, P = spec(np.concatenate([x[int((t - .025) * fs):int((t + .025) * fs)] for t in sel]), fs)
        Vs.append(bands_from(f, P))
    return np.array(Vs)


if __name__ == '__main__':
    a = None; tag = 'full'
    if 'nosub' in sys.argv:
        A_, L_ = V.sung('aa'); a = G.build(A_, L_); tag = 'nosub'
    Vs = vocalset(); R, f0s = engine(a)
    em = 10 * np.log10(np.mean(10 ** (R / 10), 0))
    out = dict(f0s=f0s, bands=[[int(x), int(y)] for x, y in zip(E[:-1], E[1:])], engine=em.round(1).tolist(),
               singers=np.median(Vs, 0).round(1).tolist(), singers_iqr=np.percentile(Vs, [25, 75], 0).round(1).tolist())
    print('F0s', f0s)
    for (x, y), e, m, lo, hi in zip(out['bands'], em, out['singers'], *out['singers_iqr']):
        print(f'{x:4d}-{y:4d}  singers {m:6.1f} [{lo:6.1f},{hi:6.1f}]  engine {e:6.1f}  diff {e - m:+5.1f}')
    json.dump(out, open(f'../renders/s2z_f2_pitch_avg_{tag}.json', 'w'), indent=1)
