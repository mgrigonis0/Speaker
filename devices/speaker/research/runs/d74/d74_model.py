"""d74: our model's sung vowels through the same measurement as VocalSet (d74_measure). One process; the planner's
settings are set on the score module directly (each candidate), the caches cleared. Pure vowels: a lone vowel token
(x[IY] ...), EY / OW sung as their first target (VocalSet's e / o are steady Italian vowels, no glide)."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.join(HERE, '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO); sys.path.insert(0, HERE)
import numpy as np
cwd = os.getcwd(); os.chdir(PROTO)
import cfg, v2, voice, score as SC, lyrics as LY  # noqa
os.chdir(cwd)
import d74_measure as MS

ARPA = {'a': 'AA', 'e': 'EY', 'i': 'IY', 'o': 'OW', 'u': 'UW'}
DUR = 0.9


def set_vowel_map(m):
    """m: VocalSet vowel -> our target name; sung through a monophthong slot"""
    for k, tgt in m.items():
        a = ARPA[k]; SC.DIPH.pop(a, None); SC.VOWEL[a] = tgt


def set_params(p):
    for k, v in p.items(): setattr(SC, k, v)
    SC._OPEN_CACHE.clear()


def sing(vowel, midi, dur=None):
    dur = DUR if dur is None else dur
    os.chdir(PROTO)
    try:
        y, sr, art, M = voice.sing('x[%s]' % ARPA[vowel], [(midi, dur)])
    finally:
        os.chdir(cwd)
    return np.asarray(y, float), sr


def point(vowel, midi):
    y, sr = sing(vowel, midi)
    r = MS.measure(y, sr)
    if not r: return None
    k = max(r, key=lambda q: r[q][3])          # the semitone it held longest (its pitch, as sung)
    return r[k][:3] + [k]


if __name__ == '__main__':
    t = time.time(); print(point('i', 50), time.time() - t); t = time.time(); print(point('u', 62), time.time() - t)
