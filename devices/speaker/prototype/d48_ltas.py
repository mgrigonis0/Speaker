"""d48: the nasal murmur's average spectrum at fine resolution (0-4 kHz, 25 Hz), singers vs ours. Per m / n / ng token
(middle 60 %, >= 50 ms): Welch (Hann 40 ms), re the token's 0-4 kHz mean; median over tokens per place.
    python3 d48_ltas.py OUT.png nus gt ours:TAG ...   (men, sung) -> plot + research/runs/d48/ltas.json"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import welch
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
FG = np.arange(50, 4000, 25.0)
out = {}
for src in sys.argv[2:]:
    S = {p: [] for p in os.environ.get('PH', 'm n ng').split()}
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        if not any(p in S for _, _, p in ph): continue
        try: x, sr = u['load']()
        except Exception: continue
        x = np.asarray(x, float)
        for a, b, p in ph:
            if p not in S or b - a < 0.05: continue
            seg = x[int((a + 0.2 * (b - a)) * sr):int((b - 0.2 * (b - a)) * sr)]
            n = int(0.04 * sr)
            if len(seg) < n: continue
            f, P = welch(seg, sr, nperseg=n, noverlap=n // 2)
            d = 10 * np.log10(np.interp(FG, f, P) + 1e-20); S[p].append(d - d.mean())
    out[src] = {p: np.median(v, 0).tolist() for p, v in S.items() if v}
    print(src, {p: len(v) for p, v in S.items()})
json.dump(dict(f=FG.tolist(), ltas=out), open(os.path.join(HERE, '..', 'research', 'runs', 'd48', os.environ.get('LTAS_OUT', 'ltas.json')), 'w'))
PL = os.environ.get('PH', 'm n ng').split()
fig, ax = plt.subplots(len(PL), 1, figsize=(10, 3.7 * len(PL)), sharex=True)
for i, p in enumerate(PL):
    for src, v in out.items():
        if p in v: ax[i].plot(FG, v[p], label=src, lw=1.5 if src.startswith('ours') else 1)
    ax[i].set_title(p); ax[i].grid(alpha=.3); ax[i].legend()
ax[-1].set_xlabel('Hz'); plt.tight_layout(); plt.savefig(sys.argv[1], dpi=80)
