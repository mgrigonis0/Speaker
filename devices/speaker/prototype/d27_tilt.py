import os, sys; sys.path.insert(0, '.')
import numpy as np, refs, d27_bench as DB, score as SC, lyrics as LY, v2
from scipy.io import wavfile
B = [(100, 1000), (1000, 2000), (2000, 3000), (3000, 4000), (4000, 5500), (5500, 7500)]
def bands(x, sr, a, b):
    s = np.asarray(x[int((a + 0.3 * (b - a)) * sr):int((b - 0.3 * (b - a)) * sr)], float)
    P = np.abs(np.fft.rfft(s * np.hanning(len(s)), 16384)) ** 2; f = np.fft.rfftfreq(16384, 1 / sr)
    tot = P[(f > 100) & (f < 7500)].sum(); return [10 * np.log10(P[(f >= lo) & (f < hi)].sum() / tot) for lo, hi in B]
M, O = [], []
for w in ('home', 'moon', 'see', 'day', 'go', 'time', 'night', 'sun', 'heart', 'love'):
    for tok in refs.find(w, mode='spoken')[:10]:
        ph = tok['phones']; v = [p for p in ph if p[2] in DB.VOW]
        if not v: continue
        x, sr, t0 = refs.load(tok, pad=0.1); M.append(bands(x, sr, v[0][0] - t0, v[0][1] - t0))
    art = SC.build(LY.parse(w, DB.notes_for(w)), v2.CPS); ph, seq = DB.our_phones(w, art); v = [p for p in ph if p[2] in DB.VOW]
    sr, x = wavfile.read('../renders/d27/%s_%s.wav' % (w, sys.argv[1])); O.append(bands(x.astype(float), sr, v[0][0], v[0][1]))
print('vowel bands', B); print('men ', np.round(np.median(M, 0), 1).tolist()); print('ours', np.round(np.median(O, 0), 1).tolist())
import glob, human_bench as HB, atlas as AT
S = []
for fn in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(fn)[:-4]
    if name.split('_')[0] not in AT.MEN or len(S) >= 80: continue
    seg = HB.labels(name); sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav')); k = 0
    for a, b, p in seg:
        if p in HB.VOWELS and b - a > 0.2 and k < 4: S.append(bands(x, sr, a, b)); k += 1
print('NUS sung men', np.round(np.median(S, 0), 1).tolist())
