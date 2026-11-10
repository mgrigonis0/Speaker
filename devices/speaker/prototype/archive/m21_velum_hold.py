"""M21 / R10 (2026-11-05): does the velum vent the oral pressure into the nose during stop holds?
Renders a scorecard line with the membrane pressure record (singer.MEM_REC: pressure on the oral / nasal side of the
velum membrane per sample) and reports, per stop hold (score [t_on, t_off]), the median oral and nasal pressure
(cmH2O) and nasal / oral. Usage: [SPEAKER_VELSUP=1] python3 m21_velum_hold.py TAG [line]  -> ../renders/m21_TAG.json"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import singer as S, lyrics as LY, score as SC, scorecard as K

tag = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else 'row'
text, notes = K.LINES[name]
art = SC.build(LY.parse(text, notes), S.CPS)
S.MEM_REC = []
y, log = S.sing(None, P0=5.7, art=art)
rec = np.concatenate(S.MEM_REC) / 980.665          # dyn/cm^2 -> cmH2O
fs = S.CH * S.CPS
rows = []
for k, ph, a, b, p in art['events']:
    if k != 'stop' or b - a < 0.02: continue
    i0, i1 = int(a * fs), int(b * fs)
    po, pn = float(np.median(rec[i0:i1, 0])), float(np.median(rec[i0:i1, 1]))
    rows.append(dict(ph=ph, t_on=round(a, 3), t_off=round(b, 3), p_oral=round(po, 2), p_nasal=round(pn, 2),
                     ratio=round(pn / po, 3) if abs(po) > 1e-3 else None))
    print('%-3s %.3f-%.3f  oral %5.2f  nasal %5.2f cmH2O  nasal/oral %s' % (ph, a, b, po, pn, rows[-1]['ratio']))
json.dump(dict(line=name, velsup=os.environ.get('SPEAKER_VELSUP', '0'), holds=rows),
          open(os.path.join(HERE, '..', 'renders', 'm21_%s.json' % tag), 'w'), indent=1)
