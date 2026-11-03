"""Slice 1 judge, words: automatic speech recognition (Whisper small.en via faster-whisper, int8 CPU; model in
WHISPER_DIR, default /home/claude/data/whisper) on our render and on the real singers' same line, scored the same way.
No prompt, no lyric hint (the recogniser is not told what is sung). Score = share of the reference words heard, in order
(longest common subsequence of words / reference length; words after the line, e.g. the singers' "merrily", do not
count against it: 1 - WER did, 2026-11-03), plus the raw transcript.
A relative yardstick only (ours vs the singers), never a fitting target; the user's ears decide.
Usage (from prototype/): python3 judge_words.py [wav/mp3 ...]   (no args: VocalSet men + judge_old + judge_geo)"""
import os, sys, json, re, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REN = os.path.join(HERE, '..', 'renders')
REF = 'row row row your boat gently down the stream'
_M = {}


def model():
    if 'm' not in _M:
        from faster_whisper import WhisperModel
        _M['m'] = WhisperModel('small.en', device='cpu', compute_type='int8',
                               download_root=os.environ.get('WHISPER_DIR', '/home/claude/data/whisper'), cpu_threads=2)
    return _M['m']


def words(s):
    return re.sub(r"[^a-z' ]", ' ', s.lower()).split()


def wer(ref, hyp):
    r, h = words(ref), words(hyp)
    d = np.zeros((len(r) + 1, len(h) + 1), int); d[:, 0] = range(len(r) + 1); d[0, :] = range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return d[-1, -1] / len(r)


def recall(ref, hyp):
    r, h = words(ref), words(hyp)
    d = np.zeros((len(r) + 1, len(h) + 1), int)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = d[i - 1, j - 1] + 1 if r[i - 1] == h[j - 1] else max(d[i - 1, j], d[i, j - 1])
    return d[-1, -1] / len(r)


def transcribe(path, seconds=None):
    import parselmouth
    snd = parselmouth.Sound(path)
    if seconds: snd = snd.extract_part(0, min(seconds, snd.duration))
    y = snd.convert_to_mono().resample(16000).values[0].astype(np.float32)
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.9
    segs, info = model().transcribe(y, language='en', beam_size=5, temperature=0.0, condition_on_previous_text=False,
                                    vad_filter=False)
    return ' '.join(s.text.strip() for s in segs)


def score(path, seconds=None):
    t = transcribe(path, seconds)
    return dict(file=os.path.basename(path), text=t, word_score=round(recall(REF, t), 3))


def rescore(path=os.path.join(REN, 'judge_words.json')):
    out = json.load(open(path))
    for grp in ('singers', 'ours'):
        for r in out.get(grp, []): r['word_score'] = round(recall(REF, r['text']), 3)
    if out.get('singers'):
        s = [r['word_score'] for r in out['singers']]
        out['singers_summary'] = dict(med=float(np.median(s)), min=float(min(s)), max=float(max(s)))
    json.dump(out, open(path, 'w'), indent=1)
    return out


if __name__ == '__main__' and sys.argv[1:2] == ['rescore']:
    o = rescore()
    for g in ('singers', 'ours'):
        for r in o[g]: print('%-24s %.2f  %s' % (r['file'], r['word_score'], r['text'][:70]))
    print(o['singers_summary']); sys.exit()


if __name__ == '__main__':
    files = sys.argv[1:]
    out = {}
    if not files:
        sing = sorted(glob.glob(os.path.join(HERE, 'refs', 'vocalset', 'male*', 'excerpts', 'straight', 'm*_row_straight.wav')))
        sing = [f for f in sing if not os.path.basename(f).startswith('m9_')]        # m9 sings an octave up (as m3)
        # the singers' excerpt continues past "stream": transcribe the first ~8 s (our line is 7.1 s at their tempo)
        out['singers'] = [score(f, 8.5) for f in sing]
        for r in out['singers']: print('%-28s %.2f  %s' % (r['file'], r['word_score'], r['text']), flush=True)
        files = [os.path.join(REN, 'judge_old.mp3'), os.path.join(REN, 'judge_geo.mp3')]
    out['ours'] = [score(f) for f in files]
    for r in out['ours']: print('%-28s %.2f  %s' % (r['file'], r['word_score'], r['text']), flush=True)
    if 'singers' in out:
        s = [r['word_score'] for r in out['singers']]
        out['singers_summary'] = dict(med=float(np.median(s)), min=float(min(s)), max=float(max(s)))
        print('singers median %.2f (%.2f-%.2f)' % (np.median(s), min(s), max(s)))
    json.dump(out, open(os.path.join(REN, 'judge_words.json'), 'w'), indent=1)
