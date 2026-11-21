"""Sing a line: words + a melody, in a chosen voice and colour -> a wav. The engine's defaults (body.json) apply.

    python3 sing.py "Happy birthday to you" "D4 D4 E4 D4 G4 F#4/1.0" --voice soprano --colour breathy -o out.wav
    python3 sing.py "Hold me close" "" --voice tenor                 (no melody: one note per syllable at the voice's
                                                                       middle note, the singers' median syllable time)
Melody: one token per syllable (the dictionary's syllables: the program says how many it expects), each a note name
(C4, F#3, Bb4) or a MIDI number, optionally /seconds (default 0.35 s; the last note 0.7 s). Shift the whole melody with
--transpose (semitones). Voices: voices.json (bass baritone tenor alto mezzo soprano) or --s (0 = the man, 1 = the woman,
in between / beyond). Colours (combine with commas): breathy airy pressed dark bright ring vibrato big small (colours_demo.py).
"""
import os, sys, json, argparse, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
COLOURS = {'breathy': {'V2_AADD': '0.08'}, 'airy': {'V2_AADD': '0.04', 'V2_PGAP': '0.04'}, 'pressed': {'SPEAKER_BREATH_P': '8'}, 'dark': {'V2_LARYNX': '1.6'},
           'bright': {'V2_LARYNX': '0'}, 'ring': {'V2_EPI_A': '0.2'}, 'vibrato': {'SPEAKER_VIB': '1'}}


def midi_of(tok):
    if re.fullmatch(r'-?\d+(\.\d+)?', tok): return float(tok)
    m = re.fullmatch(r'([A-Ga-g])([#b]?)(-?\d)', tok)
    if not m: raise SystemExit('bad note %r (use C4, F#3, Bb4 or a MIDI number)' % tok)
    return 12 * (int(m.group(3)) + 1) + NOTE[m.group(1).upper()] + {'#': 1, 'b': -1, '': 0}[m.group(2)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('text'); ap.add_argument('melody', nargs='?', default='')
    ap.add_argument('--voice', default='baritone'); ap.add_argument('--s', type=float, default=None)
    ap.add_argument('--colour', default=''); ap.add_argument('--transpose', type=float, default=0.0)
    ap.add_argument('-o', '--out', default='sing.wav')
    a = ap.parse_args()
    V = json.load(open(os.path.join(HERE, 'voices.json')))
    s = a.s if a.s is not None else float(V[a.voice]['V2_VOICE'])
    os.environ['V2_VOICE'] = str(s)
    big = {'big': -0.25, 'small': 0.25}
    for c in [c for c in a.colour.split(',') if c]:
        if c in big: os.environ['V2_VOICE_T'] = str(s + big[c]); os.environ['V2_VOICE_F'] = str(s)
        elif c in COLOURS: os.environ.update(COLOURS[c])
        else: raise SystemExit('unknown colour %r' % c)
    sys.path.insert(0, HERE)
    import lyrics as LY, line_probe as LP
    from scipy.io import wavfile
    n = len(LY.default_notes(a.text))
    if a.melody.strip():
        toks = a.melody.split()
        if len(toks) != n: raise SystemExit('the words have %d syllables; the melody has %d notes' % (n, len(toks)))
        notes = []
        for i, t in enumerate(toks):
            p, _, d = t.partition('/')
            notes.append((midi_of(p) + a.transpose, float(d) if d else (0.7 if i == n - 1 else 0.35)))
    else:
        mid = V.get(a.voice, {}).get('mid', 52) if a.s is None else 52 + 15 * s
        notes = [(mid + a.transpose, 0.35)] * (n - 1) + [(mid + a.transpose, 0.7)]
    y, fs, art = LP.render_ours(a.text, notes); x = np.nan_to_num(np.asarray(y, float))
    wavfile.write(a.out, int(fs), (x / (np.abs(x).max() + 1e-9) * 0.89 * 32767).astype(np.int16))
    print('%s: %d syllables, voice s=%.2f%s -> %s' % (a.text, n, s, (' (' + a.colour + ')') if a.colour else '', a.out))


if __name__ == '__main__':
    main()
