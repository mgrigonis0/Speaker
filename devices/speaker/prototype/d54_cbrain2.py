"""d54, pass 2 of the consonant brain: 80 fresh GTSinger phrases (lines 40-119, none seen by pass 1, none of the 22).
Starts from pass 1's adj; first scores the rules ({}) and pass 1 on these lines (pass 1 out of its own sample), then a
finer coordinate search: per group and kind, the current scale x0.9 / x1.1, and back to 1 (the rules) if it is not 1.
A change is kept only if it beats the best so far by MIN_GAIN. Resumable.
    python3 d54_cbrain2.py      -> research/runs/d54/cbrain2.json"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d54_lines as DL, d54_cbrain as C1
FN = os.path.join(DL.OUT, 'cbrain2.json'); A, B = 40, 120
MIN_GAIN = 0.005

if __name__ == '__main__':
    lines = json.load(open(DL.FN))[A:B]
    tmp = os.path.join(DL.OUT, 'cbrain2_try.json')
    if os.path.exists(FN): J = json.load(open(FN))
    else:
        J = dict(lines=[A, B], pass1=json.load(open(C1.FN))['adj'], log=[])
        J['adj'] = json.loads(json.dumps(J['pass1']))
    save = lambda: json.dump(J, open(FN, 'w'), indent=1)
    if 'rules' not in J: J['rules'] = C1.score({'hold': {}, 'tin': {}}, lines, tmp); save()
    if 'base' not in J: J['base'] = C1.score(J['adj'], lines, tmp); save()
    print('rules %.4f  pass1 %.4f  (lines %d-%d)' % (J['rules'], J['base'], A, B), flush=True)
    adj = J['adj']; best = J.get('best', J['base'])
    for g in C1.GROUPS:
        for kind in ('hold', 'tin'):
            if any(r['group'] == g and r['kind'] == kind and r.get('done') for r in J['log']): continue
            cur = adj[kind].get(g, 1.0)
            vals = sorted({round(cur * 0.9, 3), round(cur * 1.1, 3)} | ({1.0} if cur != 1.0 else set()))
            res = []
            for v in vals:
                prev = [r for r in J['log'] if r['group'] == g and r['kind'] == kind and r.get('value') == v]
                if prev: res.append((prev[0]['score'], v)); continue
                a2 = json.loads(json.dumps(adj)); a2[kind][g] = v
                t0 = time.time(); s_ = C1.score(a2, lines, tmp); res.append((s_, v))
                J['log'].append(dict(group=g, kind=kind, value=v, score=s_, best_before=best, secs=round(time.time() - t0))); save()
            s_, v = max(res)
            if s_ > best + MIN_GAIN:
                if v == 1.0: adj[kind].pop(g, None)
                else: adj[kind][g] = v
                best = s_
            J['adj'] = adj; J['best'] = best
            J['log'].append(dict(group=g, kind=kind, done=True, keep=adj[kind].get(g, 1.0), best=best)); save()
            print('%-8s %-4s %s -> keep %s (best %.4f)' % (g, kind, ' '.join('%.3f:%.4f' % (v_, s__) for s__, v_ in sorted(res, key=lambda r: r[1])), adj[kind].get(g, 1.0), best), flush=True)
    print('done', adj, best)
