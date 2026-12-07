"""d107: the d104 phrases (real | ours, same words, pitch line and timing) through the d105 analysis, so ours and the
real singer are measured identically, vowel by vowel. python3 -I d107_phrase.py"""
import os, sys, glob, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
import d105_align as AL, d105_feat as FE, d105_analyse as AN
OUT = '/home/claude/data/d107/'; AL.OUT = OUT; FE.D = OUT; AN.D = OUT
TXT = dict(m1M='where everything seemed so easy with you', w4F='would you lie with me and just forget the world')
_ph = AL.phrases
AL.phrases = lambda x, sr: (lambda s: [(s[0][0], s[-1][1])] if s else s)(_ph(x, sr))   # one phrase per file
for f in sorted(glob.glob(OUT + 'wav/*.wav')):
    b = os.path.basename(f)[:-4]; n = b.split('_')[0]
    AL.asr.pipe = lambda n=n: (lambda *a, **k: dict(text=TXT[n]))          # the known words, not Whisper's
    AL.run(dict(id=b, f=f, src='d104', singer=b, lyr=None))
for fj in sorted(glob.glob(OUT + '*.json')): FE.run(fj)
AN.group = lambda tk: 'man' if tk['id'].startswith('m') else 'woman'
E = AN.events(); pickle.dump(E, open(OUT + 'events.pkl', 'wb')); print('events', len(E))
