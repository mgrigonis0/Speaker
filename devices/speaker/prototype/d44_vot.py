"""d44: VOT measured from the signal, so that label conventions do not matter: for p / t / k before a vowel, the release
= the largest 2 ms rise of a 2 ms-step envelope (1 ms windows) between the stop's label start + 20 % and its end + 30
ms; voicing onset = the first 5 ms pitch frame (Praat cc) after the release that starts a run of >= 4 voiced frames.
VOT = onset - release; closure depth = the envelope's minimum before the release re the following vowel's middle.
    python3 d44_vot.py nus gt ours:D43C"""
import os, sys, numpy as np, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d44_corpus as C, parselmouth

def one(u):
    x, sr = u['load'](); x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9)
    pt = parselmouth.Sound(x, sr).to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=900)
    ts = np.array(pt.xs()); vf = pt.selected_array['frequency'] > 0
    w = int(0.001 * sr); c = np.concatenate([[0], np.cumsum(x * x)]); idx = np.arange(0, len(x) - w, w)
    env = 10 * np.log10((c[idx + w] - c[idx]) / w + 1e-12); et = idx / sr
    P = u['phones']; out = []
    for i in range(len(P) - 1):
        a, b, p = P[i]
        if p not in ('p', 't', 'k') or P[i + 1][2] not in C_V: continue
        m = (et >= a + 0.2 * (b - a)) & (et <= b + 0.03)
        if m.sum() < 6: continue
        e = env[m]; t = et[m]; d = e[2:] - e[:-2]; k = int(np.argmax(d)); rel = t[k + 1]
        on = None
        for j in np.where((ts > rel) & vf)[0]:
            if j + 3 < len(vf) and vf[j:j + 4].all(): on = ts[j]; break
        va, vb = P[i + 1][0], P[i + 1][1]
        vl = 10 * np.log10(np.mean(x[int((va + 0.3 * (vb - va)) * sr):int((va + 0.7 * (vb - va)) * sr)] ** 2) + 1e-12)
        clo = env[(et >= a) & (et < rel - 0.003)]
        out.append(dict(singer=u['singer'], mode=u['mode'], ph=p, vot=(on - rel) if on is not None and on - rel < 0.2 else np.nan,
                        jump=float(d[k]), clos=float(np.min(clo) - vl) if len(clo) else np.nan))
    return out

C_V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
if __name__ == '__main__':
    import pandas as pd
    R = []
    for src in sys.argv[1:]:
        for u in C.utterances(src):
            if u['sex'] != 'M' or u['mode'] not in ('sung', 'speech'): continue
            try: R += [dict(r, src=src) for r in one(u)]
            except Exception: pass
    d = pd.DataFrame(R)
    g = d.groupby(['src', 'mode', 'ph', 'singer']).agg(vot=('vot', 'median'), clos=('clos', 'median'), n=('vot', 'size')).reset_index()
    print(g.groupby(['src', 'mode', 'ph']).agg(vot=('vot', 'median'), vot_lo=('vot', 'min'), vot_hi=('vot', 'max'), clos=('clos', 'median'), singers=('singer', 'size'), n=('n', 'sum')).round(3).to_string())
    d.to_parquet(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research', 'runs', 'd44', 'vot.parquet'))
