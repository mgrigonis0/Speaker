"""Read a listening session's answers against its key and the bench (stage 0, 2026-11-10).

    python3 tools/listening_read.py <session id> <answers.json>

answers.json: what the page saved ({"session": ..., "answers": {...}}; from the page's store or its "Copy answers" text).
The key is research/listening/<id>.key.json; bench numbers come from research/runs/<tag>/table.json.
Part 1 (ratings): does the bench follow the ear? Spearman rank correlation of the closeness ratings (and of the words
understood) with each bench number of the same phrase. Part 2 (pairs): which version the ear picked, beside what the
bench says for that phrase. Writes research/listening/<id>.result.json and prints a table.
The decision rule (agreed before listening, PLAN "The scoreboard"): the distance may decide small changes on its own if
its rank correlation with the closeness ratings is -0.6 or stronger on at least 12 rated phrases.
"""
import os, re, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'devices', 'speaker', 'research')
RULE_RHO, RULE_N = -0.6, 12


def spearman(x, y):
    from scipy.stats import rankdata
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0: return None
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def phrase_stats(tag, fn):
    """bench numbers of one phrase in one run: median distance to the man, worst-point median, share of phones heard right"""
    T = json.load(open(os.path.join(RES, 'runs', tag, 'table.json')))
    r = [w for w in T if re.match(r'(hb_.+_p\d\d)_', w['fn']).group(1) == fn]
    if not r: return None
    h = [w['right_o'] for w in r if w.get('right_o') is not None]
    return dict(n=len(r), dist=float(np.median([w['ours_man1'] for w in r])), mean=float(np.mean([w['ours_man1'] for w in r])),
                peak=float(np.median([w['pk_ours_man1'] for w in r])), man=float(np.median([w['man2_man1'] for w in r])),
                heard=float(np.mean(h)) if h else None)


def main(sid, path):
    A = json.load(open(path)); A = A.get('answers', A)
    K = json.load(open(os.path.join(RES, 'listening', sid + '.key.json')))
    out = dict(session=sid, overall=A.get('_overall', ''), at=A.get('_at', ''), rate=[], pairs=[])
    for iid, it in sorted(K['rate'].items()):
        a = A.get(iid, {}); s = phrase_stats(it['tag'], it['fn'])
        if a.get('close') is None or s is None: continue
        out['rate'].append(dict(id=iid, fn=it['fn'], tag=it['tag'], close=a['close'], words=a.get('words'), note=a.get('note', ''), **s))
    R = out['rate']
    print('Part 1: %d phrases rated' % len(R))
    print('%-22s %5s %5s  %6s %6s %6s %6s  %s' % ('phrase', 'close', 'words', 'dist', 'mean', 'peak', 'heard', 'note'))
    for r in sorted(R, key=lambda r: r['dist']):
        print('%-22s %5s %5s  %6.1f %6.1f %6.1f %6s  %s' % (r['fn'][3:], r['close'], r['words'], r['dist'], r['mean'], r['peak'],
                                                           '' if r['heard'] is None else '%.0f%%' % (100 * r['heard']), r['note'][:60]))
    C = {}
    for ear in ('close', 'words'):
        for m in ('dist', 'mean', 'peak', 'heard'):
            rows = [r for r in R if r.get(ear) is not None and r.get(m) is not None]
            C['%s~%s' % (ear, m)] = dict(rho=spearman([r[ear] for r in rows], [r[m] for r in rows]), n=len(rows))
    out['correlations'] = C
    for k, v in C.items():
        print('  rank correlation %-12s %s (n %d)' % (k, 'n/a' if v['rho'] is None else '%+.2f' % v['rho'], v['n']))
    c = C['close~dist']
    out['distance_follows_ear'] = bool(c['rho'] is not None and c['rho'] <= RULE_RHO and c['n'] >= RULE_N)
    print('  rule (rho <= %.1f on >= %d phrases): the distance %s decide small changes on its own' % (RULE_RHO, RULE_N, 'MAY' if out['distance_follows_ear'] else 'may NOT'))
    print('Part 2: pairs')
    win = {}
    for iid, it in sorted(K['pairs'].items()):
        a = A.get(iid, {}); pick = a.get('pick')
        if pick is None: continue
        chosen = 'same' if pick == 'same' else it[pick]
        sa, sb = phrase_stats(it['A'], it['fn']), phrase_stats(it['B'], it['fn'])
        d = None if not sa or not sb else {it['A']: sa['dist'], it['B']: sb['dist']}
        bench = None if d is None else ('same' if abs(d[it['A']] - d[it['B']]) < 0.05 else min(d, key=d.get))
        win[chosen] = win.get(chosen, 0) + 1
        out['pairs'].append(dict(id=iid, fn=it['fn'], ear=chosen, bench=bench, dist=d, note=a.get('note', '')))
        print('  %-22s ear: %-5s bench: %-5s %s  %s' % (it['fn'][3:], chosen, bench, '' if d is None else ' / '.join('%s %.1f' % kv for kv in sorted(d.items())), a.get('note', '')[:60]))
    out['pair_votes'] = win
    agree = [p for p in out['pairs'] if p['bench'] and p['ear'] == p['bench']]
    print('  votes %s; ear and bench agree on %d of %d' % (win, len(agree), len(out['pairs'])))
    if out['overall']: print('Overall:', out['overall'])
    json.dump(out, open(os.path.join(RES, 'listening', sid + '.result.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
