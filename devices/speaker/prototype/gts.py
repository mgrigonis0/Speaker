"""GTSinger (English part; Zhang et al., NeurIPS 2024; CC BY-NC-SA 4.0; research/DATA.md): studio sung English with
manual word / phone alignment. Readers for its TextGrids and a word index.
    python3 gts.py index                 # every word -> (file, start, end, phones) in data/gtsinger/index.json
    python3 gts.py find boat down ...    # tokens of these words
"""
import os, sys, glob, json, re
ROOT = os.path.join(os.environ.get('SPEAKER_DATA', '/home/claude/data'), 'gtsinger', 'English')
INDEX = os.path.join(os.path.dirname(ROOT), 'index.json')


def textgrid(path):
    """-> {tier name: [(xmin, xmax, text)]} (ooTextFile long format, interval tiers)"""
    tiers = {}; name = None; xs = None
    for line in open(path, encoding='utf-8', errors='replace'):
        s = line.strip()
        if s.startswith('name ='): name = s.split('=', 1)[1].strip().strip('"'); tiers[name] = []
        elif s.startswith('xmin =') and name is not None: xs = [float(s.split('=')[1])]
        elif s.startswith('xmax =') and xs is not None and len(xs) == 1: xs.append(float(s.split('=')[1]))
        elif s.startswith('text =') and name is not None and xs and len(xs) == 2:
            tiers[name].append((xs[0], xs[1], s.split('=', 1)[1].strip().strip('"'))); xs = None
    return tiers


def index():
    out = {}
    for tg in sorted(glob.glob(os.path.join(ROOT, '*', '*', '*', '*', '*.TextGrid'))):
        T = textgrid(tg); wav = tg[:-9] + '.wav'
        if 'word' not in T or not os.path.exists(wav): continue
        ph = T.get('phone', [])
        for a, b, w in T['word']:
            if w.startswith('<'): continue
            p = [q for c, d, q in ph if c >= a - 1e-4 and d <= b + 1e-4]
            out.setdefault(w.lower(), []).append(dict(wav=wav, a=a, b=b, phones=p, group=tg.split(os.sep)[-3], singer=tg.split(os.sep)[-5]))
    json.dump(out, open(INDEX, 'w')); return out


def find(words):
    I = json.load(open(INDEX)) if os.path.exists(INDEX) else index()
    return {w: I.get(w, []) for w in words}


if __name__ == '__main__':
    if sys.argv[1] == 'index':
        I = index(); print(len(I), 'distinct words,', sum(len(v) for v in I.values()), 'tokens')
    else:
        for w, v in find(sys.argv[2:]).items():
            print(w, len(v), [(os.path.relpath(x['wav'], ROOT), round(x['a'], 2), round(x['b'], 2), x['phones'], x['group']) for x in v[:4]])
