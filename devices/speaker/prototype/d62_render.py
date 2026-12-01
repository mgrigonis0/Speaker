"""d62: sing the 289 GTSinger phrases (d54_lines: the singers' own words and notes) with today's default body, keep each
render and its planned phones, so our consonants can be measured on the same words as the singers' (hundreds, not the
suite's 7-24) and heard beside them. Resumable.
    python3 d62_render.py [TAG]   -> renders/lines/TAG/<i>.wav + <i>.json (phones)     (d44_corpus 'lines:TAG')"""
import os, sys, json, numpy as np, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d54_lines as DL
TAG = sys.argv[1] if len(sys.argv) > 1 else 'L62'
OUT = os.path.join(HERE, '..', 'renders', 'lines', TAG); os.makedirs(OUT, exist_ok=True)


def one(i):
    from scipy.io import wavfile
    fn = os.path.join(OUT, '%03d.wav' % i)
    if os.path.exists(fn): return i
    import voice, lyrics as LY, score as SC, d44_corpus as C
    r = json.load(open(DL.FN))[i]; notes = [tuple(n) for n in r['notes']]
    try:
        y, sr, art, M = voice.sing(r['text'], notes)
    except Exception as e:
        print('line', i, 'failed', e, flush=True); return i
    y = np.nan_to_num(np.asarray(y, float)); y = y / (np.abs(y).max() + 1e-9) * 0.89
    n_, vt, ev, T = SC.timeline(LY.parse(r['text'], notes))
    json.dump(dict(text=r['text'], song=r['song'], src=r['src'], phones=C.plan_phones(vt, ev, T)), open(fn[:-4] + '.json', 'w'))
    wavfile.write(fn, int(sr), (y * 32767).astype(np.int16))
    return i


if __name__ == '__main__':
    os.environ.setdefault('SUITE_SET', '3')
    n = len(json.load(open(DL.FN))); a_, b_ = (int(v) for v in os.environ.get('D62_SUB', '0:%d' % n).split(':'))
    with mp.get_context('fork').Pool(2) as p:
        for k, i in enumerate(p.imap_unordered(one, range(a_, b_))):
            if k % 20 == 0: print('done', k, flush=True)
    print('all', n, flush=True)
