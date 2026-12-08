"""d108: the Row bench. Ours (man and woman) sings VocalSet's "Row, row, row your boat" in each real singer's own key
and tempo, as plain notes of the song's melody (no copied pitch line or fine timing), and is measured by the d105
pipeline exactly as the 20 real singers (VocalSet straight takes: 11 men, 9 women).
    python3 -I d108_bench.py render|align|feat|events|all   [ONLY]
Key: the melody's duration-weighted median pitch = the singer's median f0 (d105 features). Tempo: the singer's sung
length (first to last aligned phoneme) / 48 eighths. Files: /home/claude/data/d108/."""
import os, sys, json, glob, subprocess, pickle
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
OUT = '/home/claude/data/d108%s/' % os.environ.get('D108_TAG', ''); os.makedirs(OUT + 'wav', exist_ok=True)   # D108_TAG: a candidate's own bench
ROW = 'row row row your boat gently down the stream merrily merrily merrily merrily life is but a dream'
# 6/8: semitones above the tonic, length in eighths; 27 syllables as lyrics.syllabify gives them
MEL = [(0, 3), (0, 3), (0, 2), (2, 1), (4, 3), (4, 2), (2, 1), (4, 2), (5, 1), (7, 6)] + \
      [(p, 1) for p in (12, 12, 12, 7, 7, 7, 4, 4, 4, 0, 0, 0)] + [(7, 2), (5, 1), (4, 2), (2, 1), (0, 6)]
assert sum(d for _, d in MEL) == 48 and len(MEL) == 27


def real_singers():
    S = []
    for f in sorted(glob.glob('/home/claude/data/d105/vs_*_straight.json')):
        d = json.load(open(f)); X = np.load(f.replace('.json', '_feat.npz'))
        if not d['phrases']: continue
        ph = d['phrases'][0]['ph']; f0 = X['f0']; f0 = f0[f0 > 0]
        S.append(dict(id=d['take']['singer'], sex='female' if d['take']['singer'].startswith('female') else 'male',
                      f0=float(np.median(f0)), length=ph[-1][3] - ph[0][2], wav=d['take']['f']))
    return S


def notes_for(s):
    w = np.repeat([p for p, _ in MEL], [d for _, d in MEL]); tonic = 69 + 12 * np.log2(s['f0'] / 440) - np.median(w)
    e = s['length'] / 48.0
    return [[round(float(tonic + p), 2), round(d * e, 3)] for p, d in MEL]


CODE = ("import sys, json, numpy as np; sys.path.insert(0, '.'); import cfg, voice; j = json.load(open(sys.argv[1])); "
        "y, sr, a, M = voice.sing(j['text'], [tuple(n) for n in j['notes']]); np.save(sys.argv[2], np.asarray(y, float))")


def render(s, only=''):
    out = OUT + 'wav/ours_%s.wav' % s['id']
    if os.path.exists(out) or only not in s['id']: return
    jf = '/tmp/d108_%s.json' % s['id']; json.dump(dict(text=ROW, notes=notes_for(s)), open(jf, 'w'))
    env = dict(os.environ, V2_BODY=s['sex'])
    r = subprocess.run([sys.executable, '-c', CODE, jf, '/tmp/d108%s_%s.npy' % (os.environ.get('D108_TAG', ''), s['id'])], cwd=PROTO, env=env, capture_output=True, text=True)
    if r.returncode: print(s['id'], 'FAILED', r.stderr[-500:]); return
    y = np.load('/tmp/d108%s_%s.npy' % (os.environ.get('D108_TAG', ''), s['id'])); y = y / (np.abs(y).max() + 1e-9) * 0.8
    wavfile.write(out, 44100, (y * 32767).astype(np.int16)); print('rendered', s['id'], '%.1f s' % (len(y) / 44100), flush=True)


def setup_pipeline():
    import d105_align as AL, d105_feat as FE, d105_analyse as AN
    AL.OUT = OUT; FE.D = OUT; AN.D = OUT
    AN.group = lambda tk: 'man' if tk['singer'].startswith('ours_male') else 'woman'
    return AL, FE, AN


if __name__ == '__main__':
    step = sys.argv[1]; only = sys.argv[2] if len(sys.argv) > 2 else ''
    S = real_singers()
    if step in ('render', 'all'):
        for s in S: render(s, only)
    AL, FE, AN = setup_pipeline()
    if step in ('align', 'all'):
        for s in S:
            f = OUT + 'wav/ours_%s.wav' % s['id']
            if os.path.exists(f): AL.run(dict(id='ours_' + s['id'], f=f, src='vocalset', singer='ours_' + s['id'], lyr=None))
    if step in ('feat', 'all'):
        for fj in sorted(glob.glob(OUT + '*.json')): FE.run(fj)
    if step in ('events', 'all'):
        E = AN.events(); pickle.dump(E, open(OUT + 'events.pkl', 'wb')); print('events', len(E))
