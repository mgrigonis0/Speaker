"""d104: word times of a real take (Whisper small.en, word timestamps), to pick phrases and time ours.
    python3 -I d104_words.py WAV OUT.json [SECONDS]"""
import sys, json, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'prototype'))
import asr
fn, out = sys.argv[1], sys.argv[2]; secs = float(sys.argv[3]) if len(sys.argv) > 3 else 90
x = asr.load(fn)[:int(secs * 16000)]
r = asr.pipe()({'raw': x, 'sampling_rate': 16000}, return_timestamps='word', chunk_length_s=30, generate_kwargs=dict(num_beams=1))
ch = [dict(w=c['text'].strip(), t0=c['timestamp'][0], t1=c['timestamp'][1]) for c in r['chunks']]
json.dump(ch, open(out, 'w'), indent=0)
for c in ch: print('%6.2f %6.2f %s' % (c['t0'], c['t1'] or -1, c['w']))
