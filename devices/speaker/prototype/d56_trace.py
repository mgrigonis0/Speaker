"""d56: trace the narrowest constriction and the lip opening through a join of a suite line (plan only).
    python3 d56_trace.py LINE T0 T1"""
import sys, numpy as np, os
os.environ.setdefault('SUITE_SET', '3')
import asr_suite as S, voice, score as SC
k, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
T, N = S.SUITE[k]; M = voice.plan(T, N); B = SC.body_geometry(M); A = np.asarray(B['areas']); cps = M['cps']
print([e[:4] for e in B['events'] if t0 - 0.05 < e[2] < t1])
for i in range(int(t0 * cps), int(t1 * cps)):
    a = A[i]; j = int(np.argmin(a[5:])) + 5
    print('%.3f  narrowest %.3f @%2d   lips %.3f' % (i / cps, a[j], j, a[-1]))
