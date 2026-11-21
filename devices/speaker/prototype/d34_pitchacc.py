"""d34: pitch accuracy of rendered suite lines: share of voiced frames (Praat, inside the vowels' middles) within 50
cents of the written note, and the share more than 3 semitones off (jumps / locks). python3 d34_pitchacc.py TAG [shift]
(V2_VOICE etc. as rendered: the plan's timing is rebuilt)"""
import os, sys
import numpy as np, parselmouth
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import asr_suite as A, lyrics as LY, score as SC, v2
tag = sys.argv[1]; sh = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
tot = []
for n, (T, N) in A.SUITE.items():
    fn = os.path.join(HERE, '..', 'renders', 'asr', tag, n + '.wav')
    if not os.path.exists(fn): continue
    NN = [(m + sh, d) for m, d in N]; art = SC.build(LY.parse(T, NN), v2.CPS)
    sr, x = wavfile.read(fn); x = x.astype(float)
    # written pitch per time from the build's notes
    ed = np.r_[0, np.cumsum([d for m, d in art['notes']])]; mid = [m for m, d in art['notes']]
    P = parselmouth.Sound(x, sr).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=1500)
    t = P.xs(); f = P.selected_array['frequency']
    # vowel middles: frames not inside any consonant event +-30 ms
    cons = np.zeros(len(t), bool)
    for e in art['events']: cons |= (t > e[2] - 0.03) & (t < e[3] + 0.03)
    k = np.clip(np.searchsorted(ed, t) - 1, 0, len(mid) - 1); tgt = 440 * 2 ** ((np.array(mid)[k] - 69) / 12)
    ok = (~cons) & (t < ed[-1]); v = ok & (f > 0)
    c = 1200 * np.log2(f[v] / tgt[v])
    r = (np.mean(np.abs(c) < 50), np.mean(np.abs(c) > 300), np.mean(f[ok] > 0)); tot.append(r)
    print('%-6s within 50c %.2f  >3st %.2f  voiced %.2f' % ((n,) + r))
print(tag, 'mean within 50c %.2f  >3st %.2f  voiced %.2f' % tuple(np.mean(tot, 0)))
