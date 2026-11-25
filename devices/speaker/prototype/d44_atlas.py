"""d44: the singers' atlas and where we stand in it. Reads research/runs/d44/tokens_*.parquet (d44_tokens.py) and, for
every measure x grouping below, takes each singer's median (>= MIN tokens), then the singers' median and spread
(the range of singer medians, and the pooled IQR); then places ours (and any reference synthesizer) against them:
  gap = ours - singers' median;  z = gap / max(half the singer range, IQR / 2, floor)
Singers = men singing plainly: NUS men 'sung', GTSinger EN-Tenor-1 'sung' (control), VocalSet men (vowel views only).
Speech (NUS read, GTSinger paired speech, LibriSpeech men) is reported beside them: which way singing moves.
    python3 d44_atlas.py [OURS_TAG ...]       -> research/runs/d44/atlas.md, atlas.json"""
import os, sys, glob, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'research', 'runs', 'd44')
MIN = 5
FLOOR = {'lev_rel': 1.5, 'b': 1.5, 'rise': 1.0, 'fall': 1.0, 'dip': 2.0, 'voiced': 0.05, 'dur': 0.01, 'F': 40.0,
         'h1h2': 1.0, 'att': 15.0, 'drift': 20.0, 'vib_rate': 0.2, 'vib_ext': 5.0, 'burst': 3.0, 'vot': 0.005,
         'clos_lev': 2.0, 'centroid': 200.0, 'vshare': 0.03, 'dF': 30.0}


def floor_of(m):
    for k in sorted(FLOOR, key=len, reverse=True):
        if m.startswith(k): return FLOOR[k]
    return 1.0


def load(names):
    D = []
    for n in names:
        f = os.path.join(OUT, 'tokens_%s.parquet' % n)
        if os.path.exists(f): D.append(pd.read_parquet(f))
    return pd.concat(D, ignore_index=True) if D else pd.DataFrame()


def derived(d):
    d = d.copy()
    for q in ('05', '10', '20', '80', '90', '95'):
        if 'F2_' + q in d: d['dF2_' + q] = d['F2_' + q] - d['F2_50']
    # vowel share of its note: the vowel's duration / (time from its start to the next vowel's start)
    d['vshare'] = np.nan
    for uid, g in d.groupby('id'):
        g = g.sort_values('t0'); vv = g[g.cls == 'vowel']
        if len(vv) < 2: continue
        st = vv.t0.values; nxt = np.r_[st[1:], np.nan]
        d.loc[vv.index, 'vshare'] = vv.dur.values / (nxt - st)
    return d


VIEWS = [
    # (name, filter (query string), group-by column(s), measures)
    ('consonant level re vowel', "cls in ['fric','stop','nasal','liquid','glide','h','affric']", ['ph'], ['lev_rel']),
    ('fricative / h band shape', "ph in ['s','sh','z','f','v','th','dh','hh','zh']", ['ph'], ['b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'centroid']),
    ('edges (largest 2 ms rise / fall)', "cls in ['fric','h','nasal','affric']", ['ph'], ['rise', 'fall', 'dip']),
    ('voicing share', "cls in ['fric','stop','h','nasal','affric']", ['ph', 'prev_cls'], ['voiced']),
    ('durations', "cls != 'sil'", ['cls'], ['dur']),
    ('vowel share of the note', "cls == 'vowel' and vshare == vshare and vshare > 0 and vshare <= 1", ['ph'], ['vshare']),
    ('vowel formants (middle)', "cls == 'vowel' and dur >= 0.1", ['ph'], ['F1_50', 'F2_50', 'F3_50']),
    ('F2 into a vowel (re its middle)', "cls == 'vowel' and dur >= 0.15", ['prev_cls'], ['dF2_05', 'dF2_10', 'dF2_20']),
    ('F2 out of a vowel (re its middle)', "cls == 'vowel' and dur >= 0.15", ['next_cls'], ['dF2_80', 'dF2_90', 'dF2_95']),
    ('vowel spectrum (band re broadband)', "cls == 'vowel' and dur >= 0.1", ['ph'], ['b0', 'b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'h1h2']),
    ('pitch: attack / drift / vibrato', "cls == 'vowel'", ['prev_cls'], ['att', 'drift', 'vib_rate', 'vib_ext']),
    ('stops: burst / VOT / closure', "cls == 'stop' and next_cls == 'vowel'", ['ph'], ['burst_1116', 'burst_1622', 'vot', 'clos_lev']),
    ('nasal murmur', "cls == 'nasal'", ['ph'], ['b0', 'b1', 'b2', 'b3', 'lev_rel']),
]


def singer_medians(d, view):
    name, q, by, ms = view
    try: s = d.query(q)
    except Exception: return pd.DataFrame()
    rows = []
    for key, g in s.groupby(['corpus', 'singer', 'mode'] + by):
        for m in ms:
            if m not in g: continue
            v = g[m].dropna()
            if len(v) >= MIN: rows.append(dict(zip(['corpus', 'singer', 'mode'] + by, key), measure=m, med=float(v.median()),
                                                q1=float(v.quantile(0.25)), q3=float(v.quantile(0.75)), n=len(v)))
    return pd.DataFrame(rows)


def main(ours_tags):
    sing = derived(load(['nus', 'gt', 'vocalset']))
    sing = sing[(sing.sex == 'M')]
    plain = sing[(sing['mode'] == 'sung') | (sing['mode'].str.startswith('sung-long_tones-straight')) | (sing['mode'].str.startswith('sung-arpeggios-straight')) | (sing['mode'].str.startswith('sung-scales-straight'))]
    speech = derived(load(['nus', 'gt', 'libri'])); speech = speech[(speech.sex == 'M') & (speech['mode'] == 'speech')]
    others = {t: derived(load([t])) for t in ours_tags}
    report = []; js = []
    for view in VIEWS:
        S = singer_medians(plain, view); Sp = singer_medians(speech, view)
        if S.empty: continue
        by = view[2]
        O = {t: singer_medians(o, view) for t, o in others.items()}
        for key, g in S.groupby(by + ['measure']):
            key = key if isinstance(key, tuple) else (key,)
            if len(g) < 2: continue
            med = float(g.med.median()); rng = float(g.med.max() - g.med.min()); iqr = float((g.q3 - g.q1).median())
            sc = max(rng / 2, iqr / 2, floor_of(key[-1]))
            sp = Sp
            for k, v in zip(by, key[:-1]): sp = sp[sp[k] == v] if not sp.empty else sp
            sp = sp[sp.measure == key[-1]] if not sp.empty else sp
            row = dict(view=view[0], group='/'.join(str(k) for k in key[:-1]), measure=key[-1], singers=len(g), n=int(g.n.sum()),
                       sing_med=med, sing_lo=float(g.med.min()), sing_hi=float(g.med.max()), iqr=iqr,
                       speech_med=float(sp.med.median()) if len(sp) else np.nan)
            for t, o in O.items():
                oo = o
                for k, v in zip(by, key[:-1]): oo = oo[oo[k] == v] if not oo.empty else oo
                oo = oo[oo.measure == key[-1]] if not oo.empty else oo
                if len(oo):
                    row[t] = float(oo.med.median()); row[t + '_n'] = int(oo.n.sum()); row[t + '_z'] = (row[t] - med) / sc
            js.append(row)
    df = pd.DataFrame(js); df.to_json(os.path.join(OUT, 'atlas.json'), orient='records', indent=1)
    L = ['# d44 atlas: men singing (NUS 6 + GTSinger tenor + VocalSet 11 for vowels) vs ' + ', '.join(ours_tags), '']
    for v in df.view.unique():
        sub = df[df.view == v]
        L.append('## ' + v); L.append('')
        cols = ['group', 'measure', 'singers', 'n', 'sing_med', 'sing_lo', 'sing_hi', 'speech_med'] + sum([[t, t + '_z'] for t in ours_tags], [])
        L.append('| ' + ' | '.join(cols) + ' |'); L.append('|' + '---|' * len(cols))
        for _, r in sub.iterrows():
            L.append('| ' + ' | '.join(('%.3g' % r[c]) if isinstance(r.get(c), float) and r.get(c) == r.get(c) else str(r.get(c, '')) for c in cols) + ' |')
        L.append('')
    for t in ours_tags:
        if t + '_z' not in df: continue
        L.append('## largest gaps: ' + t); L.append('')
        top = df[df[t + '_z'].abs() >= 2].assign(az=lambda x: x[t + '_z'].abs()).sort_values('az', ascending=False).head(60)
        for _, r in top.iterrows():
            L.append('- z %+.1f  %s / %s / %s: ours %.3g, singers %.3g [%.3g..%.3g] (n %d, %d singers), speech %.3g' % (
                r[t + '_z'], r.view, r.group, r.measure, r[t], r.sing_med, r.sing_lo, r.sing_hi, r.n, r.singers, r.speech_med))
        L.append('')
    open(os.path.join(OUT, 'atlas.md'), 'w').write('\n'.join(L))
    print('\n'.join(L[-70:]))


if __name__ == '__main__':
    main(sys.argv[1:] or ['ours_D43C'])
