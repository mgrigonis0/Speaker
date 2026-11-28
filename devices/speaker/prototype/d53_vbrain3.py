"""d53: the brain's velum, residual form (v3). v1 / v2 replaced the plan's velum rules with a learned per-nasal path; set
to the rules' own timing it still did not sing like them (the rules also carry the contact margin, the seal around
obstruents, VEL_SHUT, the sonorant closing, NVN): held-out 22 lines worse in every variant. v3 keeps the rules and learns
only a time offset of their opening (per class of the sound before the nasal) and of their closing (per class of the
sound after it): score.VB_ADJ. All zero = the rules exactly (checked). Same targets and listener as d53_vbrain (the
singers' level paths, A1-P0 nasality of vowel joins, the phone recognizer's CTC no worse than the rules + LISTEN_TOL).
    python3 d53_vbrain3.py check | fit | eval [adj.json]     -> research/runs/d53/vbadj.json"""
import os, sys, json, time, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SUITE_SET', '3')
import d53_vbrain as B
OUT = B.OUT; FN = os.environ.get('VBADJ_FILE', os.path.join(OUT, 'vbadj.json'))
D_GRID = (-0.06, -0.04, -0.02, 0.0, 0.02, 0.04, 0.06)


def _render(args):
    text, adj = args
    import voice, lyrics as LY, d44_corpus as C, v2, score as SC
    SC.VB_ADJ = adj or {}
    nsyl = sum(len(LY.syllabify(LY.pron(t))) for t in LY._tokens(text))
    M = voice.plan(text, [(50, 0.347)] * nsyl)
    y, sr, art = voice.sing_motor(M)
    ph = C.plan_phones(art['vowel_targets'], art['events'], len(art['lens']) / v2.CPS)
    y = np.nan_to_num(np.asarray(y, float))
    d = B.VT.joins([dict(id=text, phones=ph, load=lambda: (y, sr))])
    nz = B._nasality(y, sr, ph); rows = []
    if text not in B._ORAL:
        M0 = dict(M); M0['vp'] = np.zeros(len(M['tt'])); y0, sr0, a0 = voice.sing_motor(M0)
        B._ORAL[text] = B._nasality(np.nan_to_num(np.asarray(y0, float)), sr0, ph)
    for k, v in nz.items():
        if k in B._ORAL[text]:
            rows.append(dict(id=text, nas='', side='nas', cls=k[0], t=k[1], lo=float(np.median(v) - np.median(B._ORAL[text][k])), hi=np.nan))
    if rows: d = pd.concat([d, pd.DataFrame(rows)])
    return d, y.astype(np.float32), sr, [p for a_, b_, p in ph if p != 'sil'], M['vp'].copy() if 'vp' in M else None


_POOL = None
def measure(texts, adj):
    global _POOL
    if _POOL is None:
        import multiprocessing as mp; _POOL = mp.get_context('fork').Pool(2)
    res = _POOL.map(_render, [(t, adj) for t in texts])
    ds = [r[0] for r in res if len(r[0])]
    ds.append(pd.DataFrame([dict(id=t, nas='', side='lst', cls='all', t=0.0, lo=B.listen(r[1], r[2], r[3]), hi=np.nan) for t, r in zip(texts, res)]))
    return pd.concat(ds)


_LREF = {}
def lref(texts):
    k = tuple(texts)
    if k not in _LREF:
        d = measure(texts, {}); _LREF[k] = float(d[d.side == 'lst'].lo.mean())
    return _LREF[k]


def fit(adj, log):
    for (side, cls), texts in B.SNIP.items():
        best = None
        for dt in D_GRID:
            a2 = json.loads(json.dumps(adj)); a2.setdefault(side, {})[cls] = dt
            l_ = B.loss(measure(texts, a2), side, cls, lref(texts)); log.append(dict(side=side, cls=cls, dt=dt, loss=l_))
            if np.isfinite(l_) and (best is None or l_ < best[0] - 1e-9 or (abs(l_ - best[0]) < 1e-9 and abs(dt) < abs(best[1]))): best = (l_, dt)
        l0 = [r['loss'] for r in log if r['side'] == side and r['cls'] == cls and r['dt'] == 0.0][-1]
        adj.setdefault(side, {})[cls] = best[1]
        print('  %s %-8s dt %+.3f loss %.2f (rules %.2f)' % (side, cls, best[1], best[0], l0), flush=True)
        json.dump(dict(adj=adj, log=log), open(FN, 'w'), indent=1)
    return adj


if __name__ == '__main__':
    os.environ['SPEAKER_EAR_N'] = '0'
    cmd = sys.argv[1]
    if cmd == 'check':
        # all-zero offsets must give the rules' velum exactly
        r0 = _render(('give me the moon and', None)); r1 = _render(('give me the moon and', {'on': {c: 0.0 for c in B.ON}, 'off': {c: 0.0 for c in B.OFF}}))
        print('zero offsets = rules:', np.array_equal(r0[4], r1[4]) and np.array_equal(r0[1], r1[1]))
        r2 = _render(('give me the moon and', {'on': {'vfric': 0.04}}))
        print('an offset moves the velum:', not np.array_equal(r0[4], r2[4]))
    elif cmd == 'fit':
        J = json.load(open(FN)) if os.path.exists(FN) else dict(adj={}, log=[])
        t0 = time.time(); fit(J['adj'], J['log']); print('fit %.0f s' % (time.time() - t0))
    elif cmd == 'eval':
        adj = json.load(open(sys.argv[2] if len(sys.argv) > 2 else FN))['adj']
        texts = sorted({t for v in B.SNIP.values() for t in v}); d0 = measure(texts, {}); d1 = measure(texts, adj)
        for (side, cls) in B.SNIP:
            print('%-4s %-8s rules %.2f  brain %.2f' % (side, cls, B.loss(d0, side, cls), B.loss(d1, side, cls)))
        print('listener nats/phone rules %.3f brain %.3f' % (d0[d0.side == 'lst'].lo.mean(), d1[d1.side == 'lst'].lo.mean()))
