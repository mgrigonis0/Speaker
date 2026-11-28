"""d49: "home" (h ow m) formant paths, singers vs ours, aligned on the m's onset: Praat Burg (5 formants to 5 kHz,
25 ms, 5 ms step) F1-F3 at -200 .. +40 ms; medians over tokens; also the same for any (vowel, nasal) pair by env PAIR.
    PAIR='ow m' python3 d49_home.py nus ours:TAG ...  -> table + research/runs/d49/home_<pair>.json"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, parselmouth
V, N = os.environ.get('PAIR', 'ow m').split(); PREV = os.environ.get('PREV')
TS = np.arange(-0.200, 0.0401, 0.010)
out = {}
for src in sys.argv[1:]:
    R = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']; hits = [i for i in range(1, len(ph)) if ph[i][2] == N and ph[i - 1][2] == V and (not PREV or (i > 1 and ph[i - 2][2] == PREV))]
        if not hits: continue
        try:
            x, sr = u['load'](); s = parselmouth.Sound(np.asarray(x, float), sr)
            fm = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000, window_length=0.025)
        except Exception: continue
        for i in hits:
            t0 = ph[i][0]; va = ph[i - 1][0]
            row = [[fm.get_value_at_time(k, t0 + t) if t0 + t > va + 0.0125 else np.nan for t in TS] for k in (1, 2, 3)]
            R.append(row)
    R = np.array(R, float); out[src] = dict(n=len(R), med=np.nanmedian(R, 0).round(0).tolist())
    print('==', src, 'tokens', len(R))
    for k in range(3):
        print('  F%d ' % (k + 1) + ' '.join('%5.0f' % v for v in out[src]['med'][k]))
print('  t  ' + ' '.join('%5.0f' % (1000 * t) for t in TS))
os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd49'), exist_ok=True)
json.dump(dict(t=TS.tolist(), out=out), open(os.path.join(HERE, '..', 'research', 'runs', 'd49', 'home_%s_%s.json' % (V, N)), 'w'))
