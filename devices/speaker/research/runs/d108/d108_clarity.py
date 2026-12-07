"""d108: word clarity on the Row bench, Whisper small.en (prototype/asr.py), ours vs each real singer on the same song.
    python3 -I d108_clarity.py -> clarity.json"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'prototype')); sys.path.insert(0, HERE)
import asr, d108_bench as B
out = {}; CACHE = json.load(open(os.path.join(HERE, 'clarity.json'))) if os.path.exists(os.path.join(HERE, 'clarity.json')) else {}
for s in B.real_singers():
    o = '/home/claude/data/d108%s/wav/ours_%s.wav' % (os.environ.get('D108_TAG', ''), s['id'])
    hr, ho = (CACHE[s['id']]['real_text'] if s['id'] in CACHE else asr.transcribe(s['wav'])), asr.transcribe(o)
    out[s['id']] = dict(real=asr.accuracy(B.ROW, hr), ours=asr.accuracy(B.ROW, ho), real_text=hr, ours_text=ho)
    print(s['id'], '%.2f %.2f' % (out[s['id']]['real'], out[s['id']]['ours']), '|', ho, flush=True)
json.dump(out, open(os.path.join(HERE, 'clarity%s.json' % os.environ.get('D108_TAG', '')), 'w'), indent=1)
import numpy as np
for sx in ('male', 'female'):
    r = [v['real'] for k, v in out.items() if k.startswith(sx)]; o = [v['ours'] for k, v in out.items() if k.startswith(sx)]
    print(sx, 'real median %.2f ours median %.2f' % (np.median(np.maximum(r, 0)), np.median(np.maximum(o, 0))))
