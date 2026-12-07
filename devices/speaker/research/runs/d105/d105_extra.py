"""d105 extra summaries: noise between partials over the note, the envelope's ring, and a source check."""
import pickle, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d105_analyse import F12
E = pickle.load(open('/home/claude/data/d105/events.pkl', 'rb')); V = [e for e in E if 'vowel' in e and 'noise' in e]
def ps(evs, f):
    per = {}
    for e in evs:
        x = f(e)
        if x is not None: per.setdefault(e['singer'], []).append(x)
    m = [np.nanmedian(v, 0) for v in per.values() if len(v) >= 5]
    return (np.nanmedian(m, 0), np.nanmin(m, 0), np.nanmax(m, 0), len(m)) if m else None
print('noise between partials, dB re partials, octaves 125..8k; rows: note start, middle, end')
for g in ('man', 'woman'):
    for b in (0, 2, 4):
        r = ps([e for e in V if e['g'] == g], lambda e: e['noise'].astype(float)[b])
        print(g, b, np.round(r[0], 0), 'singers', r[3])
print('ring: strongest envelope peak 2-5 kHz, and its level re the 1-2 kHz minimum (dB)')
for g in ('man', 'woman'):
    for v in ('IY', 'OW', 'EH', 'AH', 'AA', 'EY', 'AY'):
        def ring(e):
            x = e['env'].astype(float)[2]; m = (F12 >= 2000) & (F12 <= 5000); n = (F12 >= 1000) & (F12 < 2000)
            if np.isnan(x[m]).all() or np.isnan(x[n]).all(): return None
            k = np.nanargmax(np.where(m, x, -np.inf)); return [F12[k], x[k] - np.nanmin(x[n]), x[k]]
        r = ps([e for e in V if e['g'] == g and e['vowel'] == v], ring)
        if r: print(g, v, 'ring at %.0f Hz (%.0f-%.0f), %.0f dB over the valley, %.0f dB re strongest partial, singers %d' % (r[0][0], r[1][0], r[2][0], r[0][1], r[0][2], r[3]))
print('high cut: frequency where the envelope falls below -40 dB re strongest (note middle)')
for g in ('man', 'woman'):
    def cut(e):
        x = e['env'].astype(float)[2]; k = np.where((F12 > 1500) & (x < -40))[0]; return F12[k[0]] if len(k) else None
    r = ps([e for e in V if e['g'] == g], cut); print(g, '%.0f Hz (%.0f-%.0f) singers %d' % (r[0], r[1], r[2], r[3]))
print('source check (men): IY envelope at 1.2 kHz and 2.5 kHz, per source')
for src in ('SSD', 'album', 'vs_'):
    r = ps([e for e in V if e['g'] == 'man' and e['vowel'] == 'IY' and e['take'].startswith(src)], lambda e: e['env'].astype(float)[2][[np.argmin(np.abs(F12 - 1200)), np.argmin(np.abs(F12 - 2500))]])
    print(src, np.round(r[0], 0) if r else None, r[3] if r else 0)
