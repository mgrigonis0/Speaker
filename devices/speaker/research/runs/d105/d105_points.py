"""d105 summaries behind the points: from events.pkl, per singer first, then across singers (median, range).
    python3 -I d105_points.py -> res.json + printed tables"""
import json, pickle
import numpy as np, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d105_analyse import F12, HOP, CLS, VOW
D = '/home/claude/data/d105/'
E = pickle.load(open(D + 'events.pkl', 'rb'))
V = [e for e in E if 'vowel' in e]; C = [e for e in E if 'cons' in e]
R = {}


def cls_of(p): return 'vowel' if p in VOW else ('pause' if p == '#' else CLS.get(p, '?'))


def across(vals_by_singer, f=np.median, min_n=5):
    """per singer f(values), then median and range across singers"""
    per = {s: f(np.array(v, float)) for s, v in vals_by_singer.items() if len(v) >= min_n}
    if not per: return None
    a = np.array(list(per.values()), float)
    return dict(med=float(np.median(a, 0).round(2)) if a.ndim == 1 else np.median(a, 0).round(2).tolist(),
                lo=float(a.min().round(2)) if a.ndim == 1 else a.min(0).round(2).tolist(),
                hi=float(a.max().round(2)) if a.ndim == 1 else a.max(0).round(2).tolist(), singers=len(per),
                n=int(sum(len(v) for s, v in vals_by_singer.items() if s in per)))


def by(evs, key, val):
    out = {}
    for e in evs:
        v = val(e)
        if v is None: continue
        out.setdefault(key(e), {}).setdefault(e['singer'], []).append(v)
    return out


def arrival(M, start, thr=-3, hold=4, sign=1):
    """first frame (ms re landmark) from start on where the band stays >= thr dB (sign 1) / < thr (sign -1) for hold frames"""
    out = np.full(M.shape[1], np.nan)
    ok = (M >= thr) if sign > 0 else (M < thr)
    for j in range(M.shape[1]):
        r = ok[start:, j]
        for i in range(len(r) - hold):
            if r[i:i + hold].all(): out[j] = (i + start - 30 if sign > 0 else i + start - 40) * HOP * 1000; break
    return out


BANDS = [(80, 300), (300, 700), (700, 1400), (1400, 2800), (2800, 5000), (5000, 10000)]   # only to print; curves keep 1/12 oct
def coarse(x):
    return [float(np.nanmedian(np.asarray(x)[(F12 >= a) & (F12 < b)])) for a, b in BANDS]


# 1. vowel entry: when each band reaches its held level (within 3 dB), by what comes before
R['entry'] = {}
for g in ('man', 'woman'):
    for pc in ('stop-', 'stop+', 'fric-', 'fric+', 'nasal', 'liquid', 'glide', 'affr', 'h', 'pause'):
        ev = [e for e in V if e['g'] == g and 'entry' in e and cls_of(e['prev']) == pc and e['dur'] > 0.25]
        if len(ev) < 10: continue
        arr = by(ev, lambda e: 0, lambda e: arrival(e['entry'].astype(float), 26))
        pre = by(ev, lambda e: 0, lambda e: e['entry'].astype(float)[20:28].mean(0))      # -50..-10 ms: the sound before
        vo = by(ev, lambda e: 0, lambda e: e.get('von'))
        a = across(arr.get(0, {}), lambda x: np.nanmedian(x, 0)); p = across(pre.get(0, {}), lambda x: np.median(x, 0))
        R['entry']['%s|%s' % (g, pc)] = dict(arrival_ms=a, before_db=p, voicing_onset_ms=across(vo.get(0, {})))
        if a: print('ENTRY %-5s %-6s n=%4d singers=%2d  arrival ms by band' % (g, pc, a['n'], a['singers']), np.round(coarse(a['med']), 0),
                    ' level before', np.round(coarse(p['med']), 0) if p else '')
# 2. vowel exit: when each band falls 3 and 20 dB, by what comes after
R['exit'] = {}
for g in ('man', 'woman'):
    for nc in ('stop-', 'stop+', 'fric-', 'fric+', 'nasal', 'liquid', 'glide', 'affr', 'pause'):
        ev = [e for e in V if e['g'] == g and 'exit' in e and cls_of(e['next']) == nc and e['dur'] > 0.25]
        if len(ev) < 10: continue
        a3 = by(ev, lambda e: 0, lambda e: arrival(e['exit'].astype(float), 20, -3, 4, -1))
        a20 = by(ev, lambda e: 0, lambda e: arrival(e['exit'].astype(float), 20, -20, 4, -1))
        x3 = across(a3.get(0, {}), lambda x: np.nanmedian(x, 0)); x20 = across(a20.get(0, {}), lambda x: np.nanmedian(x, 0))
        R['exit']['%s|%s' % (g, nc)] = dict(fall3_ms=x3, fall20_ms=x20)
        if x3: print('EXIT  %-5s %-6s n=%4d  -3 dB at' % (g, nc, x3['n']), np.round(coarse(x3['med']), 0), ' -20 dB at', np.round(coarse(x20['med']), 0) if x20 else '')
# 3. consonants (single consonant between vowels): length, level and shape over its span
R['cons'] = {}
for g in ('man', 'woman'):
    for c in sorted(CLS):
        ev = [e for e in C if e['g'] == g and e['cons'] == [c]]
        if len(ev) < 15: continue
        du = across(by(ev, lambda e: 0, lambda e: e['dur'] * 1000).get(0, {}))
        sp = across(by(ev, lambda e: 0, lambda e: e['span'].astype(float)).get(0, {}), lambda x: np.median(x, 0))
        vf = across(by(ev, lambda e: 0, lambda e: e['voiced_frac']).get(0, {}))
        R['cons']['%s|%s' % (g, c)] = dict(dur_ms=du, span_db=sp, voiced=vf)
        if du and sp:
            m = np.array(sp['med']); print('CONS  %-5s %-3s n=%4d dur %4.0f ms (%3.0f-%3.0f)  voiced %.2f  middle re vowels' % (g, c, du['n'], du['med'], du['lo'], du['hi'], vf['med'] if vf else -1),
                                          np.round(coarse(m[4:6].mean(0)), 0))
# 4. held vowels: shape, change over the note, partials, noise, level contour
R['held'] = {}
for g in ('man', 'woman'):
    for v in sorted(VOW):
        ev = [e for e in V if e['g'] == g and e['vowel'] == v and 'held' in e]
        if len(ev) < 10: continue
        ref = across(by(ev, lambda e: 0, lambda e: e['ref'].astype(float)).get(0, {}), lambda x: np.median(x, 0))
        chg = across(by(ev, lambda e: 0, lambda e: e['held'].astype(float)[4] - e['held'].astype(float)[0]).get(0, {}), lambda x: np.median(x, 0))
        lv = across(by(ev, lambda e: 0, lambda e: e['held_lv']).get(0, {}), lambda x: np.median(x, 0))
        hm = across(by(ev, lambda e: 0, lambda e: np.nanmedian(e['harm'].astype(float), 0)).get(0, {}), lambda x: np.nanmedian(x, 0))
        nz = across(by(ev, lambda e: 0, lambda e: e['noise'].astype(float)).get(0, {}), lambda x: np.nanmedian(x, 0))
        R['held']['%s|%s' % (g, v)] = dict(shape=ref, change_end_minus_start=chg, level_bins=lv, partials=hm, noise=nz)
        if ref and chg: print('HELD  %-5s %-3s n=%4d  end-start by band' % (g, v, ref['n']), np.round(coarse(chg['med']), 1), ' level by fifth', np.round(lv['med'], 1) if lv else '',
                              ' H1..H6', np.round(np.array(hm['med'][:6]), 0) if hm else '')
# 5. pitch: vibrato, scoops, ends; and pitch changes across consonants
R['pitch'] = {}
for g in ('man', 'woman'):
    ev = [e for e in V if e['g'] == g and e.get('vib') and e['dur'] > 0.6]
    for nm, f in (('vib_rate', lambda e: e['vib'][0] if e['vib_pp'] >= 30 else None), ('vib_extent_pp', lambda e: e['vib_pp']),
                  ('vib_share_with_vibrato', lambda e: float(e['vib_pp'] >= 30)), ('vib_onset_s', lambda e: e.get('vib_onset')),
                  ('f0_start_cents', lambda e: e.get('f0_start')), ('f0_end_cents', lambda e: e.get('f0_end')), ('settle_s', lambda e: e.get('settle_s'))):
        R['pitch']['%s|%s' % (g, nm)] = across(by(ev, lambda e: 0, f).get(0, {}))
    tr = [e['pitch'] for e in C if e['g'] == g and e.get('pitch')]
    trs = by([e for e in C if e['g'] == g and e.get('pitch')], lambda e: 0, lambda e: e['pitch']['mid_re_exit'] / max(e['pitch']['cons_dur'], 1e-3))
    R['pitch']['%s|change_mid_fraction_of_consonant' % g] = across(trs.get(0, {}))
    R['pitch']['%s|change_dur_s' % g] = across(by([e for e in C if e['g'] == g and e.get('pitch') and e['pitch'].get('dur')], lambda e: 0, lambda e: e['pitch']['dur']).get(0, {}))
    print('PITCH %-5s' % g, {k.split('|')[1]: (v['med'], v['lo'], v['hi']) if v else None for k, v in R['pitch'].items() if k.startswith(g)})
json.dump(R, open(D + 'res.json', 'w'))
