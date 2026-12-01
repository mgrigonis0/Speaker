"""d67: an audition of l's and r's in every position (user 07:22: "an audition of a bunch of different words containing
Ls and Rs so I can see if the model actually accounts for all words"). Each line is sung on a plain falling-rising tune,
one note per syllable (0.42 s, the line's last 1.0 s).
    [WORDS_TAG=x  env...] python3 d67_words.py   -> renders/words/<x>/words.mp3"""
import os, sys, numpy as np, subprocess, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.io import wavfile
TAG = os.environ.get('WORDS_TAG', 'default')
OUT = os.path.join(HERE, '..', 'renders', 'words', TAG); os.makedirs(OUT, exist_ok=True)
LINES_S = ["See offer words no fight to me", "sweet swans swim in sweet wine", "seven silver stars sing softly",
           "its fleece was white as snow", "kiss the sea goodbye"]
LINES = ["light love late lake lone",                 # l starting a word
         "blue play clean fly glow slow",             # l after a consonant
         "all feel cold world girl help milk",        # l ending a syllable
         "hello silly little bottle people",          # l between vowels, syllabic l
         "red run right road rose",                   # r starting a word
         "bring pray tree dream cry green",           # r after a consonant
         "free three strong spring",                  # r in longer clusters
         "car more here hair fire",                   # r ending a word
         "word bird heart turn learn",                # r-coloured vowels
         "really rule real rolling lyrics",           # both
         "when alone is night",                       # the user's n
         "girl world early morning"]
if os.environ.get('WORDS_SET') == 's': LINES = LINES_S
TUNE = [50, 52, 53, 55, 53, 52, 50, 48, 50, 52, 53, 55, 57]


def notes(n):
    return [(TUNE[k % len(TUNE)], 0.42) for k in range(n - 1)] + [(TUNE[(n - 1) % len(TUNE)], 1.0)]


def one(i):
    import lyrics as L, voice
    fn = os.path.join(OUT, 'line%02d.wav' % i)
    if not os.path.exists(fn):
        n = len(L.default_notes(LINES[i])); y, sr, art, M = voice.sing(LINES[i], notes(n))
        y = np.nan_to_num(np.asarray(y, float)); wavfile.write(fn, int(sr), (y / (np.abs(y).max() + 1e-9) * 0.89 * 32767).astype(np.int16))
    print('line', i, flush=True); return fn


if __name__ == '__main__':
    os.environ.setdefault('SUITE_SET', '3')
    with mp.get_context('fork').Pool(2) as p: fns = p.map(one, range(len(LINES)))
    parts = []
    for fn in fns:
        sr, y = wavfile.read(fn); parts += [y.astype(float) / 32767, np.zeros(int(0.8 * sr))]
    w = os.path.join(OUT, 'words.wav'); wavfile.write(w, sr, (np.concatenate(parts) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3'], check=True)
    print('done', w[:-4] + '.mp3')
