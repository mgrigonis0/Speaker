"""Intelligibility suite (d33): render a set of sung lines with the current environment and score them with Whisper
(asr.py): word accuracy per line and overall. Existing check lines + new lines chosen for phonetic coverage (most English
consonants and vowels, clusters, glides, nasals, final consonants). New lines: measured syllable timing (lyrics.default_
notes, NUS men) on a simple pentatonic melody around D3 (MIDI 45-55, the men's comfortable range).
python3 asr_suite.py TAG [names,...] [--norender]  -> renders/asr/TAG/*.wav, research/runs/asr/TAG.json"""
import os, sys, json, time
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lyrics as LY, lines as LN, d28_sw as D, d26_glide as G
NEW = ["The quick brown fox jumps over the lazy dog",
       "Twinkle twinkle little star how I wonder what you are",
       "Amazing grace how sweet the sound",
       "Hold me close and never let me go",
       "She sells sea shells by the sea shore",
       "I love you more than words can say",
       "Happy birthday to you",
       "Bright summer fields of yellow grain"]
MEL = [50, 52, 55, 52, 50, 47, 45, 47, 50, 52, 50, 48]
def melody(text):
    n = LY.default_notes(text)
    return [(MEL[i % len(MEL)], d) for i, (m, d) in enumerate(n)]
SUITE = {k: v for k, v in LN.LINES.items()}
SUITE.update({'sw': D.LINES['sw'], 'coat': G.LINES['coat'], 'wr': G.LINES['wr']})
for i, t in enumerate(NEW): SUITE['n%d' % i] = (t, melody(t))
# d34: a second set of lines (public-domain songs, pre-1929), for a larger meter: SUITE_SET=2 uses only these, 3 both
NEW2 = ['Mary had a little lamb its fleece was white as snow', 'London bridge is falling down my fair lady',
        'Old MacDonald had a farm', 'Oh my darling Clementine', 'Swing low sweet chariot coming for to carry me home',
        'Home home on the range where the deer and the antelope play', 'Jingle bells jingle bells jingle all the way',
        'Silent night holy night all is calm all is bright']
_S2 = {'m%d' % i: (t, melody(t)) for i, t in enumerate(NEW2)}
if os.environ.get('SUITE_SET', '1') == '2': SUITE = _S2
elif os.environ.get('SUITE_SET', '1') == '3': SUITE.update(_S2)
# d59 (user rule 2026-11-30): every check also at a slower tempo. SUITE_SLOW=k sings each line with every note k x as long
# (same pitches): the tract's movements and the words can then be followed (d59_trace.py on the slow line).
_SLOW = float(os.environ.get('SUITE_SLOW', '1'))
if _SLOW != 1.0:
    SUITE = {k: (t, [(p, d * _SLOW) for p, d in n]) for k, (t, n) in SUITE.items()}
if __name__ == '__main__':
    tag = sys.argv[1]; names = sys.argv[2].split(',') if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else list(SUITE)
    outd = os.path.join(HERE, '..', 'renders', 'asr', tag); os.makedirs(outd, exist_ok=True)
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'asr'), exist_ok=True)
    if '--norender' not in sys.argv:
        import line_probe as LP
        for n in names:
            fn = os.path.join(outd, n + '.wav')
            if os.path.exists(fn) and '--force' not in sys.argv: continue
            # d34: SUITE_SHIFT (semitones) moves every note (a woman's suite: the same lines in her range)
            sh_ = float(os.environ.get('SUITE_SHIFT', '0')); T_, N_ = SUITE[n]
            y, fs, art = LP.render_ours(T_, [(m + sh_, d) for m, d in N_]); x = np.nan_to_num(np.asarray(y, float))
            wavfile.write(fn, int(fs), (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
    if '--noasr' in sys.argv: sys.exit()
    import asr
    res = {}
    for n in names:
        hyp = asr.transcribe(os.path.join(outd, n + '.wav')); acc = asr.accuracy(SUITE[n][0], hyp)
        res[n] = dict(ref=SUITE[n][0], hyp=hyp, acc=round(acc, 3)); print('%-6s %.2f  %s  ->  %s' % (n, acc, SUITE[n][0], hyp), flush=True)
    tot = np.mean([r['acc'] for r in res.values()]); print('%s mean word accuracy %.3f' % (tag, tot))
    json.dump(dict(mean=tot, lines=res), open(os.path.join(HERE, '..', 'research', 'runs', 'asr', tag + '.json'), 'w'), indent=1)
