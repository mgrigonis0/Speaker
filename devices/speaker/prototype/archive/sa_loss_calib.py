"""Stage A: tract loss calibration against in-vivo data, on the fixed MRI vowel shapes (closed glottis).
Three physical loss terms, each scaled from the current values:
  wall mass  m_w x sm (k_w scales with it: in-vacuo wall resonance stays 30 Hz)
  wall resistance r_w x sr
  boundary-layer (viscous + thermal) loss x kb  (re the smooth rigid-wall value at 1 kHz; Hanna et al. 2016 fit
  ~5x a smooth dry rigid cylinder)
Targets: closed-lips resonance 150-200 Hz, bandwidth 75-100 Hz (Fant 1972); closed-glottis bandwidths, men
(Hanna, Smith & Wolfe 2016 Table II): B1 45 +- 5, B2 60 +- 15, B3 65 +- 20 Hz (medians over the 11 MRI vowels;
the neutral-vowel-like /ah/ reported too). Score = sum of squared z-scores (target centre / half-range or SD).
Usage (from prototype/): python3 sa_loss_calib.py"""
import sys, json, itertools; sys.path.insert(0, '.')
import numpy as np
import phys_tract as P, vt_model as V

N = 1 << 17


def tf(arr, k, rec='out', kb=1.0):
    src = np.zeros(N); src[0] = P.FS_INT
    out, prec, urec = P.simulate(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'],
                                 arr['br'], arr['bt'], arr['bA'], arr['blen'], N, k['tract'][0], src, np.zeros(N), 8 * 980.0,
                                 k['tract'][len(k['tract']) // 2], k.get('lip_b', -1), P.VISC_F * kb ** 2, P.FS_INT, 1.0, 1.0)
    x = {'out': out, 'p': prec}[rec]
    return np.fft.rfftfreq(N, 1 / P.FS_INT), 20 * np.log10(np.abs(np.fft.rfft(x)) + 1e-20)


SH = {v: (V.vowel(v), V.section_length(v) * len(V.vowel(v))) for v in V.VOWELS}
NETS = {v: P.build_voice(A, L, sub=False, glottis=False, nose=False) for v, (A, L) in SH.items()}
CL = P.build_voice(*SH['aa'], sub=False, glottis=False, nose=False, lips_open=False)


def scaled(arr, sm, sr):
    a = dict(arr); a['wm'] = arr['wm'] * sm; a['wk'] = arr['wk'] * sm; a['wr'] = arr['wr'] * sr; return a


def measure(sm, sr, kb):
    b = {1: [], 2: [], 3: []}; ah = None
    for v, (arr, k) in NETS.items():
        f, H = tf(scaled(arr, sm, sr), k, kb=kb); pk = P.peaks(f, H, 100, 4000, 3)
        for i in (1, 2, 3):
            if len(pk) >= i: b[i].append(pk[i - 1][1])
        if v == 'ah': ah = [round(p[1]) for p in pk]
    f, H = tf(scaled(CL[0], sm, sr), CL[1], rec='p', kb=kb); cl = P.peaks(f, H, 60, 1500, 1)[0]
    m = dict(closed_f=cl[0], closed_bw=cl[1], B1=float(np.median(b[1])), B2=float(np.median(b[2])), B3=float(np.median(b[3])), ah=ah)
    z = ((m['closed_f'] - 175) / 25) ** 2 + ((m['closed_bw'] - 87.5) / 12.5) ** 2 + ((m['B1'] - 45) / 5) ** 2 \
        + ((m['B2'] - 60) / 15) ** 2 + ((m['B3'] - 65) / 20) ** 2
    m['score'] = float(z); return m


if __name__ == '__main__':
    R = []
    m = measure(1, 1, 1); print('current', {k: (round(v, 1) if isinstance(v, float) else v) for k, v in m.items()}, flush=True)
    R.append(dict(sm=1, sr=1, kb=1, **m))
    for sm, sr, kb in itertools.product((1.0, 1.25, 1.5, 1.75), (0.8, 1.0, 1.25, 1.5), (1.0, 1.25, 1.5)):
        m = measure(sm, sr, kb); R.append(dict(sm=sm, sr=sr, kb=kb, **m))
    R.sort(key=lambda r: r['score'])
    for r in R[:8]:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    json.dump(R, open('../renders/sa_loss_calib.json', 'w'), indent=1)
