"""lr1 stage A: real sung phrases for copy synthesis. VocalSet Row, straight takes, the first line ("row row row your
boat gently down the stream", 10 syllables), per singer: the audio (24 kHz), WORLD f0 / spectral envelope /
aperiodicity every 5 ms, the aligned phones (d105), and the notes our engine needs to sing the same line in the same
time: each syllable's note starts at its vowel's onset (where the engine starts a note; its onset consonants are taken
from the note before), its pitch is the median sung f0 of its vowel.
    python3 -I prep.py  -> /home/claude/data/lr/<singer>.pkl"""
import os, sys, json, glob, pickle
import numpy as np, soundfile as sf, pyworld as pw
from scipy.signal import resample_poly
LINES = {1: ('row row row your boat gently down the stream', 0, 9, 10),
         2: ('merrily merrily merrily merrily life is but a dream', 9, 18, 17)}
LN = int(os.environ.get('LR_LINE', '1')); LINE, W0, NW, NV = LINES[LN]
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split()); FS = 24000


def prep(jf):
    d = json.load(open(jf)); s = d['take']['singer']
    ph = [q for q in d['phrases'][0]['ph'] if W0 <= q[1] < NW]
    vow = [q for q in ph if q[0] in VOW]
    if len(vow) != NV: return None, 'vowels %d' % len(vow)
    t0, t1 = ph[0][2], vow[-1][3] + 0.25
    y, sr = sf.read(d['take']['f']); y = y.mean(1) if y.ndim > 1 else y; y = resample_poly(y, FS, sr).astype(np.float64)
    a, b = max(0, int((t0 - 0.3) * FS)), min(len(y), int(t1 * FS)); y = y[a:b]; off = a / FS
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=1000, frame_period=5.0)
    sp = pw.cheaptrick(y, f0, t, FS); ap = pw.d4c(y, f0, t, FS)
    ph = [[q[0], q[1], q[2] - off, q[3] - off] for q in ph]; vow = [q for q in ph if q[0] in VOW]
    notes = []
    for i, v in enumerate(vow):
        fv = f0[int(v[2] / 0.005):int(v[3] / 0.005)]; fv = fv[fv > 0]
        m = 69 + 12 * np.log2(np.median(fv) / 440) if len(fv) else notes[-1][0]
        dur = (vow[i + 1][2] - v[2]) if i < NV - 1 else (v[3] - v[2] + 0.1)
        notes.append((round(float(m), 2), round(float(dur), 3)))
    # the first note also holds the first syllable's onset consonant (the engine starts at its note's start)
    notes[0] = (notes[0][0], round(float(vow[1][2] - ph[0][2]), 3))
    return dict(singer=s, sex='female' if s.startswith('female') else 'male', y=y.astype(np.float32), f0=f0, sp=sp.astype(np.float32),
                ap=ap.astype(np.float32), ph=ph, notes=notes, start=ph[0][2], text=LINE), None


if __name__ == '__main__':
    for jf in sorted(glob.glob('/home/claude/data/d105/vs_*_straight.json')):
        r, why = prep(jf)
        if r is None: print(jf.split('/')[-1], 'skipped:', why); continue
        pickle.dump(r, open('/home/claude/data/lr/%s%s.pkl' % (r['singer'], '' if LN == 1 else '_l%d' % LN), 'wb'))
        print(r['singer'], r['sex'], 'line %.2f s' % (len(r['y']) / FS), 'notes', ' '.join('%.1f/%.2f' % n for n in r['notes']), flush=True)
