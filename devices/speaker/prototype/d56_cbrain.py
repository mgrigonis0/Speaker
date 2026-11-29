"""d56 step 3: the consonant brain retrained on top of the new cluster timing and turbulence onset, with a guard against
collapse. d54 found that a mean over 40-80 lines hides a few collapsed lines (the voiced-stop changes broke the d / g of
"Old MacDonald" held-out while the mean rose). Score = mean clarity - GUARD x the mean of the WORST_N per-line losses
re the rules (losses only; gains are not doubled). Lines 120-199 (fresh: none seen by d54's passes, none of the 22).
Coordinate search per group x (hold, tin), scales VALUES, a change kept only if it beats the best by MIN_GAIN. Resumable.
    D56_ENV='K=V,K=V' python3 d56_cbrain.py     -> research/runs/d56/cbrain.json"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d54_lines as DL
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd56'); FN = os.path.join(OUT, 'cbrain.json')
GROUPS = ('sib', 'stop_vl', 'stop_vd', 'fric', 'nasal', 'liquid', 'glide', 'h')
VALUES = (0.85, 1.18)
A, B = 120, 200
GUARD, WORST_N, MIN_GAIN = 1.0, 4, 0.005
ENV = dict(kv.split('=', 1) for kv in os.environ.get('D56_ENV', '').split(',') if kv)


def run(adj, lines, tmp):
    json.dump({'adj': adj}, open(tmp, 'w'))
    return DL.judge(lines, dict(ENV, SPEAKER_CBRAIN=tmp))


def guarded(lp, base_lp):
    d = np.minimum(np.asarray(lp) - np.asarray(base_lp), 0.0)
    return float(np.mean(lp) + GUARD * np.mean(np.sort(d)[:WORST_N]))


if __name__ == '__main__':
    lines = json.load(open(DL.FN))[A:B]; tmp = os.path.join(OUT, 'cbrain_try.json')
    J = json.load(open(FN)) if os.path.exists(FN) else dict(env=ENV, lines=[A, B], adj={'hold': {}, 'tin': {}}, log=[])
    save = lambda: json.dump(J, open(FN, 'w'), indent=1)
    if 'base_lp' not in J:
        m, lp = run(J['adj'], lines, tmp); J['base'] = m; J['base_lp'] = lp; J['best'] = guarded(lp, lp); save()
    adj = J['adj']; best = J['best']; print('rules %.4f (lines %d-%d, %d)' % (J['base'], A, B, len(lines)), flush=True)
    for g in GROUPS:
        for kind in ('hold', 'tin'):
            if any(r.get('done') and r['group'] == g and r['kind'] == kind for r in J['log']): continue
            res = []
            for v in VALUES:
                prev = [r for r in J['log'] if r['group'] == g and r['kind'] == kind and r.get('value') == v]
                if prev: res.append((prev[0]['score'], v)); continue
                a2 = json.loads(json.dumps(adj)); a2[kind][g] = v; t0 = time.time()
                m, lp = run(a2, lines, tmp); s_ = guarded(lp, J['base_lp'])
                worst = sorted(zip(np.asarray(lp) - np.asarray(J['base_lp']), [r['text'] for r in lines]))[:2]
                J['log'].append(dict(group=g, kind=kind, value=v, mean=m, score=s_, best_before=best, worst=[(round(d, 2), t) for d, t in worst], secs=round(time.time() - t0)))
                res.append((s_, v)); save()
            s_, v = max(res)
            if s_ > best + MIN_GAIN: adj[kind][g] = v; best = s_
            J['adj'] = adj; J['best'] = best
            J['log'].append(dict(group=g, kind=kind, done=True, keep=adj[kind].get(g, 1.0), best=best)); save()
            print('%-8s %-4s %s -> keep %s (best %.4f)' % (g, kind, ' '.join('%.2f:%.4f' % (v_, s__) for s__, v_ in sorted(res, key=lambda r: r[1])), adj[kind].get(g, 1.0), best), flush=True)
    print('done', adj, best)
