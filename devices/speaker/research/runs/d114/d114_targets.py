"""d114 stage A: the envelope targets. Per voice, vowel and pitch band, the real singers' held-vowel envelope (partial
levels re the strongest, on the 1/12-octave grid; d105 events, note middle = bins 1-3), per singer median first, then
the median and middle half across singers. Commercially safe sets only (VocalSet, LM-SSD, AlbumDB; Ghosthack excluded).
Style per take: VocalSet = classical, LM-SSD / AlbumDB = pop. The user chose the blend (2026-12-08 01:45): targets pool
both styles; the pop / classical difference is reported.
Singers are split per voice: every third (sorted by name) is held out for checking only.
    python3 -I d114_targets.py -> /home/claude/data/d114/targets.pkl, targets.txt, fig_targets.png"""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
from d105_analyse import F12
OUT = '/home/claude/data/d114/'; os.makedirs(OUT, exist_ok=True)
E = [e for e in pickle.load(open('/home/claude/data/d105/events.pkl', 'rb')) if 'vowel' in e and 'env' in e and e.get('f0')]
style = lambda e: 'classical' if e['take'].startswith('vs_') else 'pop'
PB = {'man': [(0, 10000), (0, 150), (150, 220), (220, 1000)], 'woman': [(0, 10000), (0, 260), (260, 400), (400, 2000)]}   # (0, 10000) = all pitches pooled (the fit uses these)
singers = {g: sorted({e['singer'] for e in E if e['g'] == g}) for g in ('man', 'woman')}
HOLD = {g: set(s[2::3]) for g, s in singers.items()}


def env_mid(e):
    x = e['env'].astype(float)[1:4]
    return np.nanmedian(x, 0) if np.isfinite(x).any() else None


def cell(evs):
    per = {}
    for e in evs:
        x = env_mid(e)
        if x is not None: per.setdefault(e['singer'], []).append(x)
    m = [np.nanmedian(v, 0) for v in per.values() if len(v) >= 2]
    if not m: return None
    m = np.array(m)
    with np.errstate(all='ignore'):
        n_ok = np.sum(np.isfinite(m), 0)
        return dict(med=np.nanmedian(m, 0), q1=np.nanpercentile(m, 25, 0), q3=np.nanpercentile(m, 75, 0), n=n_ok, singers=len(m),
                    events=sum(len(v) for v in per.values() if len(v) >= 2))


T = {}
for g in ('man', 'woman'):
    for v in sorted({e['vowel'] for e in E}):
        for lo, hi in PB[g]:
            sel = [e for e in E if e['g'] == g and e['vowel'] == v and lo <= e['f0'] < hi]
            for part, keep in (('fit', lambda e: e['singer'] not in HOLD[g]), ('held', lambda e: e['singer'] in HOLD[g])):
                for sty in ('blend', 'pop', 'classical'):
                    c = cell([e for e in sel if keep(e) and (sty == 'blend' or style(e) == sty)])
                    if c: T[(g, v, (lo, hi), part, sty)] = c
pickle.dump(dict(T=T, F12=F12, HOLD=HOLD, PB=PB), open(OUT + 'targets.pkl', 'wb'))
B = [(300, 600), (600, 1000), (1000, 1600), (1600, 2200), (2200, 2800), (2800, 3500), (3500, 4500)]
bm = lambda x, a, b: np.nanmedian(x[(F12 >= a) & (F12 < b)])
with open(os.path.join(HERE, 'targets.txt'), 'w') as f:
    f.write('fit-set targets (blend): median dB re the strongest partial by band; singers; flag ! = under 4 singers\n')
    f.write('bands: ' + ' '.join('%d-%d' % b for b in B) + '\n')
    for (g, v, pb, part, sty), c in sorted(T.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2])):
        if part != 'fit' or sty != 'blend': continue
        f.write('%-5s %-3s f0 %4d-%-4d %2d singers %s  %s\n' % (g, v, pb[0], pb[1], c['singers'], '!' if c['singers'] < 4 else ' ',
                ' '.join('%6.1f' % bm(c['med'], a, b) for a, b in B)))
    f.write('\npop minus classical (fit set, all pitches pooled per vowel), by band:\n')
    for g in ('man', 'woman'):
        for v in ('AA', 'AH', 'EH', 'IY', 'OW', 'UW', 'AY', 'IH'):
            pc = [cell([e for e in E if e['g'] == g and e['vowel'] == v and e['singer'] not in HOLD[g] and style(e) == s]) for s in ('pop', 'classical')]
            if pc[0] and pc[1] and pc[0]['singers'] >= 2 and pc[1]['singers'] >= 2:
                f.write('%-5s %-3s (%d pop / %d classical singers) %s\n' % (g, v, pc[0]['singers'], pc[1]['singers'], ' '.join('%+6.1f' % (bm(pc[0]['med'], a, b) - bm(pc[1]['med'], a, b)) for a, b in B)))
print('cells', len(T), 'held-out singers', {g: sorted(h) for g, h in HOLD.items()})
