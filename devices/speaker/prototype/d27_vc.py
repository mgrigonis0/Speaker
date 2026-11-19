"""D27: the vowel's last 120 ms into a final m / n: F2 (and F1) at -120 -80 -50 -30 -15 ms before the nasal, men (spoken
LibriSpeech, word-final m / n after ow ay iy uw ey) vs ours (bench renders).  python3 d27_vc.py TAG"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs, d27_bench as DB
from scipy.io import wavfile
T = (-0.12, -0.08, -0.05, -0.03, -0.015)
def track(x, sr, tn):
    F = parselmouth.Sound(np.asarray(x, float), sr).to_formant_burg(time_step=0.003, max_number_of_formants=5, maximum_formant=5000)
    return [F.get_value_at_time(2, tn + d) for d in T]
tag = sys.argv[1]
for w in ('home', 'time', 'dream', 'moon', 'rain', 'mine', 'down', 'sun'):
    M = []
    for tok in refs.find(w, mode='spoken')[:15]:
        ph = tok['phones']
        if ph[-1][2] not in ('m', 'n'): continue
        x, sr, t0 = refs.load(tok, pad=0.1); M.append(track(x, sr, ph[-1][0] - t0))
    import score as SC, lyrics as LY, v2
    art = SC.build(LY.parse(w, DB.notes_for(w)), v2.CPS); ph, seq = DB.our_phones(w, art)
    sr, x = wavfile.read(os.path.join(HERE, '..', 'renders', 'd27', '%s_%s.wav' % (w, tag))); o = track(x.astype(float), sr, ph[-1][0])
    print('%-6s men F2 %s | ours %s' % (w, np.round(np.nanmedian(M, 0)).astype(int).tolist(), np.round(o).astype(int).tolist()))
