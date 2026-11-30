"""Sing the user's poem (2026-11-30) with today's default body: men's voice, a plain D minor tune per stanza (line 1
rises, 2 falls back, 3 climbs, 4 resolves), one note per syllable, 0.38 s each, the last of a line 1.0 s.
    [POEM_TAG=x POEM_LINES=4] python3 d60_poem.py   -> renders/poem/[x/]poem.mp3 (+ line wavs)"""
import os, sys, numpy as np, subprocess, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.io import wavfile
OUT = os.path.join(HERE, '..', 'renders', 'poem', os.environ.get('POEM_TAG', '')); os.makedirs(OUT, exist_ok=True)
NL = int(os.environ.get('POEM_LINES', '20'))   # the first NL lines
POEM = """Now's a time to write
See offer words no fight to me
When possible to ride a dragon
When alone is night
Us solemn creep as sole
Though heavy grim but whole
And sky as coal no pulling wagon
Gunning towards a goal
Wet the breath and smell no better
Leaves a man to wonder whether
All this endless bitter dragging
Presents one with a letter
Old as time ironic gag
Zig turns out to be a Zag
Funny trick to leave you hanging
Smoldering a soggy rag
In the envelope a hint
In a very childish print
When you're done with all this bragging
Don't forget a breath mint""".split('\n')
TUNE = [[50, 50, 52, 53, 55, 57, 55], [57, 55, 53, 52, 53, 55, 53, 52], [50, 52, 53, 55, 57, 58, 57, 55, 57],
        [55, 53, 52, 50, 49, 50]]


def notes(i, n):
    c = TUNE[i % 4]; idx = np.round(np.linspace(0, len(c) - 1, n)).astype(int)
    return [(c[k], 0.38) for k in idx[:-1]] + [(c[-1], 1.0)]


def one(i):
    import lyrics as L, voice
    fn = os.path.join(OUT, 'line%02d.wav' % i)
    if not os.path.exists(fn):
        n = len(L.default_notes(POEM[i])); y, sr, art, M = voice.sing(POEM[i], notes(i, n))
        y = np.nan_to_num(np.asarray(y, float)); wavfile.write(fn, int(sr), (y / (np.abs(y).max() + 1e-9) * 0.89 * 32767).astype(np.int16))
    print('line', i, flush=True); return fn


if __name__ == '__main__':
    with mp.get_context('fork').Pool(2) as p: fns = p.map(one, range(min(NL, len(POEM))))
    parts = []
    for i, fn in enumerate(fns):
        sr, y = wavfile.read(fn); parts += [y.astype(float) / 32767, np.zeros(int((1.1 if i % 4 == 3 else 0.45) * sr))]
    w = os.path.join(OUT, 'poem.wav'); wavfile.write(w, sr, (np.concatenate(parts) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3'], check=True)
    print('done', w[:-4] + '.mp3')
