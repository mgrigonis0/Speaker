"""d89: her clarity meter and line bench (female run, step 1).
Row Row Row Your Boat as each of VocalSet's women 1-9 sang it (straight tone; notes, times and syllables from
Annotated-VocalSet, both CC BY 4.0), rendered with this process's environment (V2_BODY=female ...), phrases split at
rests >= 0.3 s (shorter rests folded into the note before), joined with the women's rests; plus her suite: the 16 Whisper
suite lines n0-n7, m0-m7 an octave up (SUITE_SHIFT 12). Score: Whisper word accuracy (asr.py, clipped at 0).
    python3 -I d89_bench.py TAG          -> runs/d89/TAG.json (+ wavs under renders/d89/TAG)
    python3 -I d89_bench.py --women      -> the real women's Row files through the same Whisper (the ceiling)"""
import os, sys, json, glob
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
AV = '/home/claude/data/annot_vocalset/x/Annotated VocalSet/extended 4/with file header/straight'
VS = '/home/claude/data/vocalset/data_by_singer'
ROW = 'row row row your boat gently down the stream merrily merrily merrily merrily life is but a dream'
WORDS = {'row': 'row', 'your': 'your', 'boat': 'boat', 'gent': 'gently', 'down': 'down', 'the': 'the', 'stream': 'stream',
         'mer': 'merrily', 'life': 'life', 'is': 'is', 'but': 'but', 'a': 'a', 'dream': 'dream'}


def sylls(k, t0):
    """the syllables of the phrase starting at t0 (in order)"""
    return _sy(k)[round(t0, 4)]


def _sy(k):
    d = {}
    for t0, ns in _groups(k): d[round(t0, 4)] = [n[2] for n in ns]
    return d


def _groups(k):
    rows = []
    for ln in open(os.path.join(AV, 'f%d_row_straight.csv' % k)).read().splitlines()[16:]:
        c = [x.strip() for x in ln.split(',')]
        if len(c) > 15 and c[4] in ('Sound', 'Rest'): rows.append((float(c[1]), float(c[2]), c[4], c[14], c[15]))
    out = []; cur = []; t0 = None
    for i, (a, b, ty, m, w) in enumerate(rows):
        nxt = rows[i + 1][0] if i + 1 < len(rows) else b
        if ty == 'Rest':
            if b - a >= 0.3 and cur: out.append((t0, cur)); cur = []
            elif cur: cur[-1][1] += nxt - a
            continue
        if not cur: t0 = a
        cur.append([int(m), nxt - a, w])
    if cur: out.append((t0, cur))
    return out


def phrases(k):
    rows = []
    for ln in open(os.path.join(AV, 'f%d_row_straight.csv' % k)).read().splitlines()[16:]:
        c = [x.strip() for x in ln.split(',')]
        if len(c) > 15 and c[4] in ('Sound', 'Rest'): rows.append((float(c[1]), float(c[2]), c[4], c[14], c[15]))
    out = []; cur = []; t0 = None
    for i, (a, b, ty, m, w) in enumerate(rows):
        nxt = rows[i + 1][0] if i + 1 < len(rows) else b
        if ty == 'Rest':
            if b - a >= 0.3 and cur: out.append((t0, cur)); cur = []
            elif cur: cur[-1][1] += nxt - a
            continue
        if not cur: t0 = a
        cur.append([int(m), nxt - a, w])
    if cur: out.append((t0, cur))
    res = []
    for t0, ns in out:
        text = ' '.join(WORDS[w] for w in [n[2] for n in ns] if w in WORDS)
        res.append((t0, text, [(m, d) for m, d, w in ns]))
    return res


if __name__ == '__main__':
    sys.path.insert(0, PROTO); os.chdir(PROTO)
    import asr
    if sys.argv[1] == '--women':
        r = {}
        for k in range(1, 10):
            f = glob.glob(os.path.join(VS, 'female%d' % k, 'excerpts', 'straight', '*row*'))[0]
            h = asr.transcribe(f); r['f%d' % k] = dict(hyp=h, acc=round(max(0.0, asr.accuracy(ROW, h)), 3)); print(k, r['f%d' % k], flush=True)
        json.dump(dict(mean=float(np.mean([v['acc'] for v in r.values()])), lines=r), open(os.path.join(HERE, 'women.json'), 'w'), indent=1)
        print('women mean', np.mean([v['acc'] for v in r.values()])); sys.exit()
    tag = sys.argv[1]; outd = os.path.join(PROTO, '..', 'renders', 'd89', tag); os.makedirs(outd, exist_ok=True)
    import line_probe as LP, asr_suite as AS
    res = {}
    for k in range(1, 10):
        fn = os.path.join(outd, 'row_f%d.wav' % k); ys = []; fs = None; t = 0.0
        for t0, text, notes in phrases(k):
            y, fs, art = LP.render_ours(text, notes); y = np.nan_to_num(np.asarray(y, float))
            if ys: ys.append(np.zeros(int(max(0.0, t0 - t) * fs)))
            ys.append(y); t = t0 + sum(d for m, d in notes)
        x = np.concatenate(ys); wavfile.write(fn, int(fs), (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
        h = asr.transcribe(fn); res['row_f%d' % k] = dict(hyp=h, acc=round(max(0.0, asr.accuracy(ROW, h)), 3)); print('row_f%d' % k, res['row_f%d' % k], flush=True)
    for n in ['n%d' % i for i in range(8)] + ['m%d' % i for i in range(8)]:
        T_, N_ = (AS.SUITE.get(n) or AS._S2[n]); fn = os.path.join(outd, n + '.wav')
        y, fs, art = LP.render_ours(T_, [(m + 12, d) for m, d in N_]); x = np.nan_to_num(np.asarray(y, float))
        wavfile.write(fn, int(fs), (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
        h = asr.transcribe(fn); res[n] = dict(ref=T_, hyp=h, acc=round(max(0.0, asr.accuracy(T_, h)), 3)); print(n, res[n]['acc'], h, flush=True)
    row = np.mean([v['acc'] for k_, v in res.items() if k_.startswith('row')]); su = np.mean([v['acc'] for k_, v in res.items() if not k_.startswith('row')])
    json.dump(dict(row=row, suite=su, clarity=(row + su) / 2, lines=res), open(os.path.join(HERE, tag + '.json'), 'w'), indent=1)
    print('%s row %.3f suite %.3f clarity %.3f' % (tag, row, su, (row + su) / 2))
