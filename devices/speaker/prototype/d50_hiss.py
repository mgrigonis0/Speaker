"""d50: the hiss map. Per phone token: the 4-11 kHz level (dB) of its middle 60 % (`mid`) and of the 30 ms after it
(`leak`, into the next sound), both re the utterance's vowel reference (median over vowels >= 0.1 s of their middle
0-11 kHz level); voiced share (Praat cc). Singers (NUS / GTSinger men, sung) give per-phone medians; ours (renders/asr
TAG) is ranked by its excess over them.    python3 d50_hiss.py TAG   -> research/runs/d50/hiss_*.parquet + the map"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, parselmouth
from scipy.signal import stft
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd50'); os.makedirs(OUT, exist_ok=True)


def one(u):
    x, sr = u['load'](); x = np.asarray(x, float)
    if sr < 32000: return []
    f, t, Z = stft(x, sr, nperseg=int(0.01 * sr), noverlap=int(0.005 * sr)); P = np.abs(Z) ** 2
    hf = 10 * np.log10(P[(f >= 4000) & (f < 11000)].sum(0) + 1e-14); al = 10 * np.log10(P[f < 11000].sum(0) + 1e-14)
    pt = parselmouth.Sound(x, sr).to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=900)
    pts = np.array(pt.xs()); pf = pt.selected_array['frequency']
    ph = u['phones']; vr = [np.median(al[(t >= a + 0.3 * (b - a)) & (t <= b - 0.3 * (b - a))]) for a, b, p in ph if p in V and b - a >= 0.1]
    vr = [v for v in vr if np.isfinite(v)]
    if not vr: return []
    ref = float(np.median(vr)); rows = []
    for i, (a, b, p) in enumerate(ph):
        if p == 'sil' or b - a < 0.03: continue
        m = (t >= a + 0.2 * (b - a)) & (t <= b - 0.2 * (b - a)); lk = (t > b) & (t <= b + 0.03)
        if m.sum() < 1: continue
        vm = (pts >= a) & (pts <= b)
        nx = ph[i + 1][2] if i + 1 < len(ph) else 'sil'
        rows.append(dict(id=u['id'], t0=a, ph=p, next=nx, prev=ph[i - 1][2] if i else 'sil', dur=b - a,
                         mid=float(np.median(hf[m])) - ref, leak=float(np.median(hf[lk])) - ref if lk.sum() else np.nan,
                         voiced=float(np.mean(pf[vm] > 0)) if vm.sum() else np.nan))
    return rows


def table(src):
    fn = os.path.join(OUT, 'hiss_%s.parquet' % src.replace(':', '_'))
    if os.path.exists(fn) and not src.startswith('ours'): return pd.read_parquet(fn)
    R = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        try: R += one(u)
        except Exception: pass
    d = pd.DataFrame(R); d.to_parquet(fn); return d


if __name__ == '__main__':
    S = pd.concat([table('nus').assign(src='nus'), table('gt').assign(src='gt')])
    ref = S.groupby('ph').agg(mid_s=('mid', 'median'), leak_s=('leak', 'median'), voiced_s=('voiced', 'median'), n_s=('mid', 'size'))
    O = table('ours:' + sys.argv[1]).join(ref, on='ph')
    O['ex_mid'] = O.mid - O.mid_s; O['ex_leak'] = O.leak - O.leak_s
    print('per phone (ours - singers, median dB; voiced ours / singers):')
    g = O.groupby('ph').agg(n=('mid', 'size'), ex_mid=('ex_mid', 'median'), ex_leak=('ex_leak', 'median'), voiced=('voiced', 'median'), voiced_s=('voiced_s', 'first'))
    print(g.sort_values('ex_mid', ascending=False).round(1).to_string())
    print('\nlargest single excesses (> 6 dB):')
    O['ex'] = O[['ex_mid', 'ex_leak']].max(axis=1)
    print(O[O.ex > 6].sort_values('ex', ascending=False)[['id', 't0', 'prev', 'ph', 'next', 'mid', 'mid_s', 'leak', 'leak_s', 'voiced']].round(2).head(40).to_string())
