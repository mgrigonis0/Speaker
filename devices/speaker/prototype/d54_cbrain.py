"""d54: train the brain's consonant timing on whole lines. Coordinate search over per-group scales of the rules' hold and
movement time (score.CB), judged by d54_lines (Whisper smooth clarity of our renders of the GTSinger tenor's own phrases,
the first N; the 22 suite lines are held out). A change is kept only if it beats the current best by MIN_GAIN.
    python3 d54_cbrain.py fit N     -> research/runs/d54/cbrain.json (adj, log)"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d54_lines as DL
OUT = DL.OUT; FN = os.environ.get('CBRAIN_FILE', os.path.join(OUT, 'cbrain.json'))
GROUPS = ('sib', 'stop_vl', 'stop_vd', 'fric', 'nasal', 'liquid', 'glide', 'h')
VALUES = {'hold': (0.8, 1.25), 'tin': (0.8, 1.25)}
MIN_GAIN = 0.005                     # nats / token: a gain smaller than this is not kept (no drift on noise)


def score(adj, lines, tmp):
    json.dump({'adj': adj}, open(tmp, 'w'))
    return DL.judge(lines, {'SPEAKER_CBRAIN': tmp})[0]


if __name__ == '__main__':
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    lines = json.load(open(DL.FN))[:n]
    J = json.load(open(FN)) if os.path.exists(FN) else dict(adj={'hold': {}, 'tin': {}}, log=[])
    adj = J['adj']; tmp = os.path.join(OUT, 'cbrain_try.json')
    if 'base' not in J:
        J['base'] = score(adj, lines, tmp); json.dump(J, open(FN, 'w'), indent=1)
    best = J.get('best', J['base']); print('start %.4f' % best, flush=True)     # resume from the best so far
    for g in GROUPS:
        for kind in ('hold', 'tin'):
            if any(r['group'] == g and r['kind'] == kind for r in J['log']): continue    # resumable
            cur = adj[kind].get(g, 1.0); res = []
            for v in VALUES[kind]:
                a2 = json.loads(json.dumps(adj)); a2[kind][g] = v
                t0 = time.time(); s_ = score(a2, lines, tmp); res.append((s_, v))
                J['log'].append(dict(group=g, kind=kind, value=v, score=s_, best_before=best, secs=round(time.time() - t0)))
                json.dump(J, open(FN, 'w'), indent=1)
            s_, v = max(res)
            if s_ > best + MIN_GAIN:
                adj[kind][g] = v; best = s_; J['adj'] = adj; J['best'] = best
            print('%-8s %-4s %s -> keep %s (best %.4f)' % (g, kind, ' '.join('%.2f:%.4f' % (v_, s__) for s__, v_ in res), adj[kind].get(g, 1.0), best), flush=True)
            json.dump(J, open(FN, 'w'), indent=1)
    print('done', adj, best)
