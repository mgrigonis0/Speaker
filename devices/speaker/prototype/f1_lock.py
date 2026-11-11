"""S1 probe (Fable, 2026-11-11, plan revision 2): where do the folds stop voicing on held vowels, and is it the vowel's F1?

    V2_BODY=female python3 f1_lock.py <cmH2O> aa ii ii:aa:0.3 ...   ('ii:aa:0.3' = ii moved 30 % toward aa)

One json line per shape: F1 of the shape, the top voiced note (pitch found, level within 10 dB of the row's loudest),
and the rows (Q, f0, voiced share, dB). Read rows by eye too: a jump above F1 counts as voiced. Record: runs/s1/note.md.
"""
import cfg  # noqa: F401  (body.json settings)
import sys, json, numpy as np, v2, score as SC, sv_fit, parselmouth
QS = (1.0, 1.4, 1.8, 2.2, 2.6, 3.0, 3.5, 4.0, 4.6, 5.3)
def shape(spec):                       # 'ii' or 'ii:aa:0.3' = ii moved 30 % toward aa (the 9 shape numbers)
    T = SC.targets(); p = spec.split(':'); x = T[p[0]].copy()
    if len(p) == 3: a = float(p[2]); x = (1 - a) * x + a * T[p[1]]
    return x
def held(x, q, P0, n=47, dur=0.85):
    A, L = SC.frame_areas(x, n); nf = int(dur * v2.CPS); N = int(nf / v2.CPS * v2.FS)
    y, ug, ag = v2.synth(np.repeat(A[None], nf, 0), np.full(nf, L), np.zeros(nf), np.ones(nf),
                         np.full(nf, q * v2.F0_Q1), v2.lung(N, P0))
    seg = np.asarray(y[int(0.35 * 44100):int(0.75 * 44100)], float)
    p = parselmouth.Sound(seg, 44100).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=900).selected_array['frequency']
    vc = float(np.mean(p > 0)); f0 = float(np.median(p[p > 0])) if vc > 0 else 0.0
    return f0, vc, float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12))
if __name__ == '__main__':
    P0 = float(sys.argv[1])
    for spec in sys.argv[2:]:
        x = shape(spec); A, L = SC.frame_areas(x, 47); F1 = float(sv_fit.formants4(A, L)[0])
        rows = [(q,) + tuple(round(v, 2) for v in held(x, q, P0)) for q in QS]
        top = max(r[3] for r in rows); ok = [r[1] for r in rows if r[1] > 0 and r[3] >= top - 10 and r[2] >= 0.5]
        print(json.dumps(dict(body=v2.BODY, P0=P0, shape=spec, F1=round(F1), top_voiced=max(ok) if ok else 0, rows=rows)), flush=True)
