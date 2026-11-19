"""d30: the "sweet" tokens the ear judged, side by side: plan timing (s, w holds, note, pitch) and the d29 cues.
python3 d30_tokens.py TAG  (renders/d29 or d30: sweet_TAG, sells_TAG, sw_TAG)"""
import os, sys, json
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lines as LN, lyrics as LY, score as SC, v2, d28_sw as D, d27_bench as B, d29_swsl as S
tag = sys.argv[1]; d = sys.argv[2] if len(sys.argv) > 2 else 'd29'
M = S.model('spoken')
L = {'sweet': ('sweet', B.notes_for('sweet')), 'sells': LN.LINES['sells'], 'sw': D.LINES['sw']}
rows = []
for name, (T, N) in L.items():
    fn = os.path.join(HERE, '..', 'renders', d, '%s_%s.wav' % (name, tag))
    sr, x = wavfile.read(fn); x = x.astype(float) / 32768
    sy = LY.parse(T, N); art = SC.build(sy, v2.CPS); ev = art['events']
    for i, e in enumerate(ev[:-1]):
        if e[1].lower() == 's' and ev[i + 1][1].lower() == 'w' and abs(ev[i + 1][2] - e[3]) < 0.005:
            nxt = ev[i + 2][2] if i + 2 < len(ev) else ev[i + 1][3] + 0.25
            r = S.measure(x, sr, e[2], e[3], ev[i + 1][3], ev[i + 1][3] + 0.04, nxt)
            p = M.predict_proba(np.array([[r[f] for f in S.FEATS]]))[0, 1]
            prev = ev[i - 1][1] if i and abs(ev[i - 1][3] - e[2]) < 0.005 else '-'
            rows.append(dict(tok='%s@%.2f' % (name, e[2]), prev=prev, s_ms=round((e[3] - e[2]) * 1000), w_ms=round((ev[i + 1][3] - ev[i + 1][2]) * 1000),
                             vow_ms=round((nxt - ev[i + 1][3]) * 1000), p_l=round(float(p), 2), **{k: round(v) if abs(v) > 20 else round(v, 1) for k, v in r.items()}))
keys = ['tok', 'prev', 's_ms', 'w_ms', 'vow_ms', 'p_l', 'scent', 'F2_on', 'F2_min', 'F3_son', 'F1_on', 'son_lvl', 'vson', 'von_ms', 'rise']
print(' '.join('%8s' % k[:8] for k in keys))
for r in rows: print(' '.join('%8s' % str(r[k])[:8] for k in keys))
json.dump(rows, open(os.path.join(HERE, '..', 'research', 'runs', 'd30', 'tokens_%s.json' % tag), 'w'), indent=0)
