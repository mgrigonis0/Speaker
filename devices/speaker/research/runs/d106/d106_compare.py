"""d106: the d105 points measured again on the Ghosthack dry vocals, side by side with d105 (same code, same measures).
Per singer first (>= 3 events), then the median across singers; the range across singers in brackets.
    python3 -I d106_compare.py"""
import os, sys, pickle
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'd105'))
from d105_analyse import F12, HOP, CLS, VOW
SETS = {'d105': pickle.load(open('/home/claude/data/d105/events.pkl', 'rb')), 'ghost': pickle.load(open('/home/claude/data/d106/events.pkl', 'rb'))}


def per_singer(evs, f, k=3):
    per = {}
    for e in evs:
        try: x = f(e)
        except Exception: x = None
        if x is not None and not (np.ndim(x) == 0 and np.isnan(x)): per.setdefault(e['singer'], []).append(x)
    m = {s: np.nanmedian(v, 0) for s, v in per.items() if len(v) >= k}
    return m


def fmt(m, d=0):
    if not m: return '   -'
    a = np.array(list(m.values()), float)
    if a.ndim > 1: return str(np.round(np.nanmedian(a, 0), d))
    return ('%.' + str(d) + 'f [%.' + str(d) + 'f..%.' + str(d) + 'f] (%d)') % (np.median(a), a.min(), a.max(), len(a))


def row(name, f, sel=lambda e: True, d=0, k=3):
    out = []
    for nm, E in SETS.items():
        for g in ('man', 'woman'):
            out.append('%s %s %s' % (nm, g[0], fmt(per_singer([e for e in E if e['g'] == g and sel(e)], f, k), d)))
    print('%-34s | ' % name + ' | '.join(out))


V = lambda e: 'vowel' in e
band = lambda x, a, b: np.nanmedian(x[(F12 >= a) & (F12 < b)])
def cut(e):
    x = e['env'].astype(float)[2]; k = np.where((F12 > 1500) & (x < -40))[0]; return F12[k[0]] if len(k) else None
def ring(e, lo=2000, hi=5000):
    x = e['env'].astype(float)[2]; m = (F12 >= lo) & (F12 <= hi); n = (F12 >= 1000) & (F12 < 2000)
    if np.isnan(x[m]).all() or np.isnan(x[n]).all(): return None
    k = np.nanargmax(np.where(m, x, -np.inf)); return np.array([F12[k], x[k] - np.nanmin(x[n])])
print('1 high cut (Hz, envelope < -40 dB)')
row('  all held vowels', cut, lambda e: V(e) and 'env' in e)
print('2-3 ring: [Hz, dB over the 1-2 kHz valley]')
for v in ('IY', 'EY', 'OW', 'AY', 'AH', 'EH'):
    row('  ' + v, ring, lambda e, v=v: V(e) and 'env' in e and e['vowel'] == v, k=2)
print('6 over the note: 0.7-5 kHz end - start (dB); level of the last fifth (dB)')
row('  0.7-5 kHz change', lambda e: band(e['held'].astype(float)[4] - e['held'].astype(float)[0], 700, 5000), lambda e: V(e) and 'held' in e, 1)
row('  last fifth level', lambda e: e['held_lv'][4], lambda e: V(e) and 'held' in e, 1)
print('7 noise between partials (dB re partials), octaves 125..8k, note middle')
row('  noise', lambda e: e['noise'].astype(float)[2], lambda e: V(e) and 'noise' in e)
print('8 vowel entry: ms until 0.7-5 kHz is within 3 dB (median over 0.7-5 kHz bands)')
def arrive(e):
    M = e['entry'].astype(float); m = (F12 >= 700) & (F12 < 5000); out = []
    for j in np.where(m)[0]:
        r = M[26:, j] >= -3
        for i in range(len(r) - 4):
            if r[i:i + 4].all(): out.append((i + 26 - 30) * HOP * 1000); break
    return np.median(out) if out else None
for grp, cls in (('after stops/fricatives', ('stop-', 'stop+', 'fric-', 'fric+', 'affr')), ('after nasals', ('nasal',)), ('after l r w y', ('liquid', 'glide'))):
    row('  ' + grp, arrive, lambda e, cls=cls: V(e) and 'entry' in e and CLS.get(e['prev'], '-') in cls and e['dur'] > 0.25, k=2)
print('9 hiss top: 5-10 kHz in the middle of s / f, re the vowels (dB)')
row('  s', lambda e: band(e['span'].astype(float)[4:6].mean(0), 5000, 10000), lambda e: 'cons' in e and e['cons'] == ['S'], k=2)
print('11 vowel exit: ms (re the exit) when 0.7-5 kHz first falls 3 dB, into a consonant')
def fall(e):
    M = e['exit'].astype(float); m = (F12 >= 700) & (F12 < 5000); out = []
    for j in np.where(m)[0]:
        r = M[20:, j] < -3
        for i in range(len(r) - 4):
            if r[i:i + 4].all(): out.append((i + 20 - 40) * HOP * 1000); break
    return np.median(out) if out else None
row('  into stops/fricatives', fall, lambda e: V(e) and 'exit' in e and CLS.get(e['next'], '-').startswith(('stop', 'fric')) and e['dur'] > 0.25, k=2)
print('12 consonant length between vowels (ms)')
for c in ('S', 'T', 'D', 'L', 'M', 'N', 'R', 'W'):
    row('  ' + c, lambda e: e['dur'] * 1000, lambda e, c=c: 'cons' in e and e['cons'] == [c], k=2)
print('14-15 pitch')
row('  change 10-90 % (s)', lambda e: e['pitch'].get('dur'), lambda e: 'cons' in e and e.get('pitch'), 2, k=2)
row('  change halfway, share of consonant', lambda e: e['pitch']['mid_re_exit'] / max(e['pitch']['cons_dur'], 1e-3), lambda e: 'cons' in e and e.get('pitch'), 2, k=2)
row('  vibrato depth (cents p-p)', lambda e: e['vib_pp'], lambda e: V(e) and e.get('vib_pp') is not None and e['dur'] > 0.6, k=2)
row('  vibrato rate (Hz)', lambda e: e['vib'][0] if e['vib_pp'] >= 30 else None, lambda e: V(e) and e.get('vib') and e['dur'] > 0.6, 1, k=2)
row('  settles on pitch (s)', lambda e: e.get('settle_s'), lambda e: V(e) and e.get('settle_s') is not None, 2, k=2)
