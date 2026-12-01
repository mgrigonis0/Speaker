"""Stanza 1 of the user's poem, a lower voice (A minor, E2-E3) on a new tune with a varied rhythm: pickups, short-long
pairs, a held peak on 'write', a run up 'possible to ride', a leading tone (G#) before the last 'night'. Today's
default body.    python3 d68_low.py   -> renders/poem/s1_low/poem.mp3"""
import os, sys, numpy as np, subprocess, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.io import wavfile
import d60_poem as P
OUT = os.path.join(HERE, '..', 'renders', 'poem', os.environ.get('POEM_TAG', 's1_low')); os.makedirs(OUT, exist_ok=True)
SHIFT = int(os.environ.get('POEM_SHIFT', '0'))   # semitones (s1_bass: -5 with V2_VOICE=-0.26, the bass's folds)
TUNE = [[(45, .30), (47, .15), (48, .60), (47, .30), (52, 1.20)],                                   # Now's a time to write
        [(52, .45), (50, .15), (48, .30), (47, .60), (45, .30), (48, .45), (47, .15), (45, 1.00)],  # See, offer words no fight to me
        [(43, .20), (45, .40), (47, .20), (48, .20), (50, .20), (52, .60), (50, .20), (48, .40), (47, .80)],  # When possible to ride a dragon
        [(45, .30), (44, .15), (45, .75), (47, .30), (45, 1.60)]]                                   # When alone is night


def one(i):
    import voice
    fn = os.path.join(OUT, 'line%02d.wav' % i)
    if not os.path.exists(fn):
        y, sr, art, M = voice.sing(P.POEM[i], [(p + SHIFT, d) for p, d in TUNE[i]])
        y = np.nan_to_num(np.asarray(y, float)); wavfile.write(fn, int(sr), (y / (np.abs(y).max() + 1e-9) * 0.89 * 32767).astype(np.int16))
    return fn


if __name__ == '__main__':
    with mp.get_context('fork').Pool(2) as p: fns = p.map(one, range(4))
    parts = []
    for i, fn in enumerate(fns):
        sr, y = wavfile.read(fn); parts += [y.astype(float) / 32767, np.zeros(int((0.35 if i < 3 else 0.6) * sr))]
    w = os.path.join(OUT, 'poem.wav'); wavfile.write(w, sr, (np.concatenate(parts) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3'], check=True); print('done', w[:-4] + '.mp3')
