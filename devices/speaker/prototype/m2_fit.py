"""m2 (plan revision 4): the one body batch on "muffled". Renders the men's phrases at each setting and reads the vowel
balance per token as `m1` does (middle half of each vowel; bands re 100-500 Hz; ours - man, median over tokens).

  python3 m2_fit.py fit            the grid on the fit songs (05 / 11): baseline, V2_BL alone, V2_BL + each V2_AADD
  python3 m2_fit.py judge <tag>... the test songs (15 / 20) for the named grid tags (and the baseline)
  python3 m2_fit.py women <tag>    the women's phrases (V2_BODY=female, un-refitted), all songs, old vs <tag>
-> research/runs/m2/{fit,judge,women}.json
Objective of the fit: the sum of squares of the 2-3 and 3-5 kHz medians (ours - man). Nothing else is fitted here.
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, yardsticks as Y, m1

OUT = os.path.join(bench.RUNS, 'm2'); os.makedirs(OUT, exist_ok=True)
BL = '2.25'                                                  # part (a), calibrated on Hanna 2016 (closed_bw.json)
GRID = {'m2_base': {}, 'm2_bl': {'V2_BL': BL}}
for a in ('0.045', '0.035', '0.028', '0.022'):
    GRID['m2_a%s' % a[2:]] = {'V2_BL': BL, 'V2_AADD': a}
FIT = [(f, i) for f, i in bench.FULL if f.split('_')[2] in bench.FIT_SONGS]
TEST = [(f, i) for f, i in bench.FULL if f.split('_')[2] in bench.TEST_SONGS]


def vowel_rows(tag, phrases):
    rows = []
    for f, i in phrases:
        fn = bench.fn_of(f, i, tag)
        try:
            J, seg = Y.load(fn)
        except Exception as e:
            print('  skip', fn, repr(e)[:80]); continue
        So = m1.sig_file(os.path.join(HB.REN, fn + '.wav'), seg)
        Sm = m1.sig_file(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (J['name'], J['idx'])), seg)
        for a, b, p in seg:
            if p not in HB.VOWELS or b - a < 0.06: continue
            o, m = m1.tok_bal(So, a, b), m1.tok_bal(Sm, a, b)
            if o is None or m is None: continue
            rows.append(dict(f=f, p=p, h=m1.height(p), d=(np.array(o['100-500']) - np.array(m['100-500'])).tolist()))
    return rows


def summ(rows):
    d = np.array([r['d'] for r in rows])
    out = dict(n=len(rows), all=np.round(np.median(d, 0), 2).tolist())
    for h in ('close', 'open'):
        s = np.array([r['d'] for r in rows if r['h'] == h])
        if len(s): out[h] = np.round(np.median(s, 0), 2).tolist()
    out['obj'] = round(float(out['all'][2] ** 2 + out['all'][3] ** 2), 2)
    return out


def show(tag, s):
    print('%-10s n %3d obj %6.2f  ' % (tag, s['n'], s['obj']) + '  '.join('%s %+5.1f' % kv for kv in zip(m1.BN, s['all'])), flush=True)


def go(which, phrases, tags, extra=None):
    path = os.path.join(OUT, which + '.json'); R = json.load(open(path)) if os.path.exists(path) else {}
    for tag in tags:
        env = dict(os.environ, **GRID.get(tag, {}), **(extra or {}))
        bench.render_all(tag, phrases, env, 2)
        s = summ(vowel_rows(tag, phrases)); s['settings'] = GRID.get(tag, {}); R[tag] = s
        json.dump(R, open(path, 'w'), indent=1); show(tag, s)
    return R


if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'fit':
        go('fit', FIT, list(GRID))
    elif w == 'judge':
        go('judge', TEST, ['m2_base'] + sys.argv[2:])
    elif w == 'women':
        W = bench.FULL_W
        go('women', W, ['m2_base', sys.argv[2]], extra=dict(V2_BODY='female'))
