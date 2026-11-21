"""d34: is the ASR meter fair at high notes? Whisper word accuracy on REAL singers (GTSinger English, Control_Group
phrases = normal technique) by the phrase's median note. python3 d34_ref_asr.py [singer,...] [per_bin]
-> research/runs/d34/ref_asr.json"""
import os, sys, glob, json, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import asr
SING = sys.argv[1].split(',') if len(sys.argv) > 1 else ['EN-Alto-1', 'EN-Alto-2', 'EN-Tenor-1']
K = int(sys.argv[2]) if len(sys.argv) > 2 else 6
BINS = [(40, 52), (52, 58), (58, 63), (63, 67), (67, 71), (71, 80)]
res = {}
for s in SING:
    items = []
    for j in glob.glob('/home/claude/data/gtsinger/English/%s/*/*/Control_Group/*.json' % s):
        w = j[:-5] + '.wav'
        if not os.path.exists(w): continue
        d = json.load(open(j)); words = [x['word'] for x in d if x['word'] not in ('<SP>', '<AP>')]
        notes = [n for x in d for n, dd in zip(x['note'], x['note_dur']) if n > 0 for _ in range(max(1, int(dd * 20)))]
        if len(words) < 4 or not notes: continue
        items.append((float(np.median(notes)), w, ' '.join(words)))
    random.Random(0).shuffle(items)
    for lo, hi in BINS:
        sel = [it for it in items if lo <= it[0] < hi][:K]
        if not sel: continue
        acc = []
        for m, w, t in sel:
            h = asr.transcribe(w); acc.append(asr.accuracy(t, h))
        res.setdefault(s, {})['%d-%d' % (lo, hi)] = dict(n=len(sel), acc=round(float(np.mean(acc)), 2), median_note=round(float(np.median([x[0] for x in sel])), 1))
        print(s, lo, hi, res[s]['%d-%d' % (lo, hi)], flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd34', 'ref_asr.json'), 'w'), indent=1)
