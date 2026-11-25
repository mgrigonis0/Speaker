"""d43: our h's voicing by context, on the 22 suite lines (renders/asr/TAG): share of 5 ms frames with a pitch (Praat
cc 75-1000 Hz) inside the h (5 ms in from each end), split by what precedes it (a voiced sound ending < 30 ms before the
h -> 'after voiced', else 'after pause'), and the h's level dip re the following vowel. Singers (d39_hvoice): after a
voiced sound 1.00 (n 8), after silence 0.45 (n 527).
    python3 d43_hvoice.py TAG"""
import os, sys, glob, numpy as np, parselmouth
os.environ.setdefault('SUITE_SET', '3')
import lyrics as LY, score as SC, asr_suite as S
from scipy.io import wavfile
tag = sys.argv[1]; R = {'after voiced': [], 'after pause': []}; rows = []
for fn in sorted(glob.glob('../renders/asr/%s/*.wav' % tag)):
    k = os.path.basename(fn)[:-4]
    if k not in S.SUITE: continue
    sr, x = wavfile.read(fn); x = x.astype(float); x = x / (np.abs(x).max() + 1e-9)
    pt = parselmouth.Sound(x, sr).to_pitch_cc(time_step=0.005, pitch_floor=75, pitch_ceiling=1000)
    ts = pt.xs(); f0 = pt.selected_array['frequency']
    T_, N_ = S.SUITE[k]; notes, vt, ev, Tend = SC.timeline(LY.parse(T_, N_))
    for e in ev:
        if e[1].lower() not in ('hh', 'h'): continue
        a, b = e[2], e[3]; m = (ts >= a + 0.005) & (ts <= b - 0.005)
        if m.sum() < 3: continue
        prev_v = any(tv < a - 0.02 for tv, v in vt) and a > 0.3
        prev_ev = [q for q in ev if q[3] <= a + 1e-6 and q[3] > a - 0.03]
        voiceless_prev = any(q[1].lower() in ('p', 't', 'k', 'f', 's', 'sh', 'th', 'ch') for q in prev_ev)
        ctx = 'after voiced' if (prev_v and not voiceless_prev) else 'after pause'
        share = float(np.mean(f0[m] > 0))
        lv = 10 * np.log10(np.mean(x[int(a * sr):int(b * sr)] ** 2) + 1e-12)
        nv = [tv for tv, v in vt if tv >= b - 0.02]
        vl = 10 * np.log10(np.mean(x[int((nv[0] + 0.05) * sr):int((nv[0] + 0.15) * sr)] ** 2) + 1e-12) if nv else np.nan
        R[ctx].append(share); rows.append('%s %.2f %-12s voiced %.2f  level re vowel %.1f' % (k, a, ctx, share, lv - vl))
for r in rows: print(r)
for c in R:
    if R[c]: print('%s: n %d voiced share %.2f' % (c, len(R[c]), np.mean(R[c])))
