"""d106: the d105 analysis on the Ghosthack dry vocals the user supplied (2026-12-07: "good material ... of professional
singing, the Dry folder contains them. just analyze for now"). Analysis only: these are royalty-free sample packs
licensed for music making; whether they may train a model is not settled, so nothing here trains anything.
Singers: woman "female17" (Advent 2017 Day 1, left channel: the two channels differ), woman "jaki" (2020 Day 16),
man "rock" (2020 Day 16), man "demitri" (AC2024 Day 22, Intro and Chorus lead; harmonies left out).
    python3 -I d106_run.py align|feat|analyse"""
import os, sys, glob, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
G = '/home/claude/data/ghosthack/'; OUT = '/home/claude/data/d106/'; os.makedirs(OUT, exist_ok=True)
import d105_align as AL, d105_feat as FE, d105_analyse as AN
AL.OUT = OUT; FE.D = OUT; AN.D = OUT


def takes():
    T = []
    for f in sorted(glob.glob(G + 'a1dc*/*/Dry/*.wav')):
        T.append(dict(id='gh_female17_' + os.path.basename(f)[:20].replace(' ', '_'), f=f, src='ghosthack', singer='female17', lyr=None, ch=0))
    for nm, sg in (('Rock', 'rock'), ('Jaki', 'jaki')):
        for f in sorted(glob.glob(G + 'Ghosthack_Adv*/*/%s/*/Dry/*.wav' % nm)):
            T.append(dict(id='gh_%s_%s' % (sg, os.path.basename(f)[13:15].strip()), f=f, src='ghosthack', singer=sg, lyr=None))
    for f in sorted(glob.glob(G + 'Ghosthack_-_AC*/*/*/Dry/*.wav')):
        if 'Intro' in f or 'Chorus' in f:
            T.append(dict(id='gh_demitri_' + ('intro' if 'Intro' in f else 'chorus'), f=f, src='ghosthack', singer='demitri', lyr=None))
    return T


# one channel for the 2017 pack (its channels differ): wrap wavfile.read used by both stages
from scipy.io import wavfile as _wf
_read = _wf.read
CH = {}
def read_ch(fn):
    sr, x = _read(fn)
    if x.ndim == 2 and CH.get(fn) is not None: x = x[:, CH[fn]]
    return sr, x
AL.wavfile.read = read_ch; FE.wavfile.read = read_ch
_group = AN.group
AN.group = lambda tk: 'woman' if tk['singer'] in ('female17', 'jaki') else ('man' if tk['singer'] in ('rock', 'demitri') else _group(tk))

if __name__ == '__main__':
    T = takes()
    for t in T:
        if 'ch' in t: CH[t['f']] = t['ch']
    step = sys.argv[1]
    if step == 'align':
        for t in T: AL.run(t)
    elif step == 'feat':
        for fj in sorted(glob.glob(OUT + '*.json')): FE.run(fj)
    elif step == 'analyse':
        import pickle
        E = AN.events(); pickle.dump(E, open(OUT + 'events.pkl', 'wb'))
        print('events', len(E), 'vowels', sum('vowel' in e for e in E), 'consonant spans', sum('cons' in e for e in E))
