"""d69: which source makes our s's unfading top and its missing 8-10 kHz body, in context (user 19:46: "the Ss are hissy,
I dont like the Ss in a lot of cases"). Sings two suite lines with s's in context (sw "sweet swans swim in sweet wine",
m0 "mary had a little lamb its fleece was white as snow"), the s's middle halves pooled: bands re 4-8 kHz.
    [env] TAG=x python3 d69_ssrc.py"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SUITE_SET', '3')
import voice, asr_suite as AS, score as SC, lyrics as LY, d44_corpus as C
from scipy.signal import welch
B = [(2000, 4000), (4000, 8000), (8000, 10000), (10000, 12000), (12000, 16000), (16000, 18000), (18000, 20000)]
P = None; n = 0
for ln in ('sw', 'm0'):
    t, nt = AS.SUITE[ln]; y, sr, art, M = voice.sing(t, nt); y = np.asarray(y, float)
    _, vt, ev, T = SC.timeline(LY.parse(t, nt)); ph = C.plan_phones(vt, ev, T)
    for a, b, p in ph:
        if p != 's' or b - a < 0.06: continue
        s = y[int((a + .25 * (b - a)) * sr):int((b - .25 * (b - a)) * sr)]
        if len(s) < 1024: continue
        f, Q = welch(s, sr, nperseg=1024); Q = Q / Q[(f >= 4000) & (f < 8000)].sum(); P = Q if P is None else P + Q; n += 1
L = lambda lo, hi: 10 * np.log10(P[(f >= lo) & (f < hi)].sum() / n + 1e-20)
print('%-10s n %d  ' % (os.environ.get('TAG', '?'), n) + ' '.join('%d-%dk %+5.1f' % (lo // 1000, hi // 1000, L(lo, hi)) for lo, hi in B))
