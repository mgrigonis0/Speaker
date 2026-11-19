"""d31: F1 / F2 across the vowel before a word-final nasal (10 points, 5-95 % of the vowel), men's ow+m vs ow+n
(spoken / sung), and ours. python3 d31_traj.py men  |  ours WAV V0 V1"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
P = np.linspace(0.05, 0.95, 10)
def traj(x, sr, a, b):
    F = parselmouth.Sound(x, sr).to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
    med = lambda k, t: np.nanmedian([F.get_value_at_time(k, u) for u in np.arange(t - 0.006, t + 0.0061, 0.002)])
    return np.array([[med(k, a + p * (b - a)) for p in P] for k in (1, 2)])
if __name__ == '__main__':
    if sys.argv[1] == 'men':
        import refs; out = {}
        for mode in ('spoken', 'sung'):
            for nas in ('m', 'n'):
                R = []
                for tok, k in refs.find_phones(['ow', nas], mode=mode):
                    ph = tok['phones']
                    if k + 2 != len(ph) or ph[k][1] - ph[k][0] < 0.08: continue
                    try: x, sr, t0 = refs.load(tok, pad=0.1); R.append(traj(x, sr, ph[k][0] - t0, ph[k][1] - t0))
                    except Exception: pass
                    if len(R) >= 150: break
                R = np.array(R); med = np.nanmedian(R, 0); out['%s_%s' % (mode, nas)] = med.tolist()
                print('%-6s ow+%s n %3d F2 %s' % (mode, nas, len(R), ' '.join('%4d' % v for v in med[1])))
                print('              F1 %s' % ' '.join('%4d' % v for v in med[0]))
        json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd31', 'traj_men.json'), 'w'))
    else:
        from scipy.io import wavfile
        sr, x = wavfile.read(sys.argv[2]); t = traj(x.astype(float), sr, float(sys.argv[3]), float(sys.argv[4]))
        print('%-14s F2 %s' % (os.path.basename(sys.argv[2])[:14], ' '.join('%4d' % v for v in t[1]))); print('               F1 %s' % ' '.join('%4d' % v for v in t[0]))
