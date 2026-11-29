"""d54: whole-line judging for the brain's training. The training lines are the GTSinger tenor's own sung phrases
(EN-Tenor-1, Control_Group: words, notes; pop songs, none of the 22 held-out suite lines): split at breaths / rests,
one note per syllable (a melisma becomes its first note held for the word's syllable's whole time), only phrases
whose words are all in the dictionary and whose syllables match the notes. The judge: our render of the phrase with
the singer's words and notes, scored by Whisper's mean log-probability per token of the words (asr_lp's smooth
clarity: teacher-forced, the same model).
    python3 d54_lines.py build                 -> research/runs/d54/lines.json
    python3 d54_lines.py judge N [ENV=VAL ...] -> mean clarity over the first N lines with those settings"""
import os, sys, json, glob, re, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd54'); os.makedirs(OUT, exist_ok=True)
FN = os.path.join(OUT, 'lines.json')
GT = '/home/claude/data/gtsinger/English/EN-Tenor-1/*/*/Control_Group/*.json'


def build():
    import lyrics as LY
    out = []; seen = set()
    for js in sorted(glob.glob(GT)):
        song = js.split('/')[-3]
        try: W = json.load(open(js))
        except Exception: continue
        cur = []
        def flush():
            if 3 <= len(cur) <= 12:
                text = ' '.join(w for w, ns in cur)
                notes = []
                ok = True
                for w, ns in cur:
                    try: syl = LY.syllabify(LY.pron(w))
                    except Exception: ok = False; break
                    if not ns: ok = False; break
                    k = len(syl)
                    if len(ns) < k: ok = False; break
                    # notes per syllable: the word's notes in order; extra notes (melisma) join the syllable before
                    parts = [ns[i:i + 1] for i in range(k - 1)] + [ns[k - 1:]]
                    for p in parts:
                        notes.append((float(p[0][0]), float(sum(e - a for m, a, e in p))))
                if ok and (song, text) not in seen and all(d > 0.05 for m, d in notes):
                    seen.add((song, text)); out.append(dict(song=song, src=js, text=text, notes=notes))
            del cur[:]
        for w in W:
            word = w.get('word', '')
            if word in ('<AP>', '<SP>', '') or not any(m > 0 for m in w.get('note', [0])):
                flush(); continue
            ns = [(m, a, e) for m, a, e in zip(w.get('note', []), w.get('note_start', []), w.get('note_end', [])) if m > 0]
            cur.append((re.sub(r"[^a-z']", '', word.lower()), ns))
        flush()
    # one phrase per (song, text); keep a song-balanced order so the first N lines span many songs
    by = {}
    for r in out: by.setdefault(r['song'], []).append(r)
    order = []
    while any(by.values()):
        for s in sorted(by):
            if by[s]: order.append(by[s].pop(0))
    json.dump(order, open(FN, 'w'), indent=0)
    print('lines', len(order), 'songs', len(set(r['song'] for r in order)))


def _render(r):
    import voice
    from scipy.io import wavfile
    y, sr, art, M = voice.sing(r['text'], [tuple(n) for n in r['notes']])
    y = np.nan_to_num(np.asarray(y, float)); y = y / (np.abs(y).max() + 1e-9) * 0.89
    fn = os.path.join(os.environ.get('D54_TMP', '/tmp'), 'd54_%d_%d.wav' % (os.getpid(), abs(hash(r['text'])) % 10 ** 8))
    wavfile.write(fn, int(sr), (y * 32767).astype(np.int16))
    return fn


_POOL = None
def judge(lines, env=None):
    """mean clarity (nats / token, higher = clearer) of our renders of these lines, with these settings (env: applied
    in fresh worker processes, so module-level switches take effect)"""
    import multiprocessing as mp, asr_lp
    env = env or {}
    ctx = mp.get_context('fork')
    old = {k: os.environ.get(k) for k in env}
    os.environ.update({k: str(v) for k, v in env.items()})
    try:
        with ctx.Pool(2) as pool:          # fresh workers per setting: score.py reads its switches at import
            fns = pool.map(_render, lines)
    finally:
        for k, v in old.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
    lp = [asr_lp.logprob(f, r['text']) for f, r in zip(fns, lines)]
    for f in fns:
        try: os.remove(f)
        except OSError: pass
    return float(np.mean(lp)), lp


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'build': build()
    elif cmd == 'judge':
        n = int(sys.argv[2]); env = dict(a.split('=', 1) for a in sys.argv[3:])
        L = json.load(open(FN))[:n]; t0 = time.time()
        m, lp = judge(L, env); print('mean %.3f over %d lines (%.0f s) %s' % (m, len(L), time.time() - t0, env))
