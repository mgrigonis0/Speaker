"""Build a listening session page (stage 0, 2026-11-10): the user's ear in one batch, answers as data.

    python3 tools/listening_page.py <session.json> <out dir>

session.json: {"id": "calib1", "title": ..., "intro": ..., "rate": [{"fn": "hb_<name>_p<idx>", "tag": "r43"}],
               "pairs": [{"fn": "hb_<name>_p<idx>", "a": "r41", "b": "r43"}], "seed": 1}
Part 1 (rate): the man, then ours; closeness 1-5 and how much of the words is understood.
Part 2 (pairs): the man, then two of our versions in blind order (A / B / same).
Writes <out>/index.html, <out>/audio/*.mp3 (anonymous names) and <out>/key.json (what each clip is: NOT published;
the answers are read against it by tools/listening_read.py). The men's clips are cut from the NUS wavs as human_bench
cuts them; they go to the private page only, never into git (licence: research/DATA.md D1).
"""
import os, sys, json, random, shutil, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REN = os.path.join(HERE, '..', 'devices', 'speaker', 'renders')
NUS_WAV = os.environ.get('NUS_WAV', '/home/claude/data/nus_wav')
LEAD = 0.40


def man_clip(fn, out):
    """the man's phrase cut as human_bench.render cuts it (LEAD before the first phone, 0.25 s after the last)"""
    p = os.path.join(REN, fn + '_r41.json')
    if not os.path.exists(p):      # the women's phrases have no r41 render (2026-11-12): any render's JSON holds the same cut
        import glob
        p = sorted(glob.glob(os.path.join(REN, fn + '_*.json')))[0]
    J = json.load(open(p))
    from scipy.io import wavfile
    sr, x = wavfile.read(os.path.join(NUS_WAV, J['name'] + '.wav')); x = x.astype(float)
    if x.ndim > 1: x = x.mean(1)
    x /= np.abs(x).max() + 1e-12
    a = int(max(0.0, J['t0'] - LEAD) * sr); b = int((J['t1'] + 0.25) * sr)
    y = np.concatenate([np.zeros(int(max(0.0, LEAD - J['t0']) * sr)), x[a:b]])
    y = y / (np.abs(y).max() + 1e-12) * 0.89
    tmp = out + '.wav'
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-b:a', '128k', out], check=True); os.remove(tmp)


def main(spec, out):
    S = json.load(open(spec)); rnd = random.Random(S.get('seed', 1))
    os.makedirs(os.path.join(out, 'audio'), exist_ok=True)
    key = {'id': S['id'], 'rate': {}, 'pairs': {}}; n = [0]

    def clip(src=None, man=None):
        n[0] += 1; name = 'c%03d.mp3' % n[0]; dst = os.path.join(out, 'audio', name)
        man_clip(man, dst) if man else shutil.copy(src, dst)
        return 'audio/' + name

    rate = list(S.get('rate', [])); rnd.shuffle(rate)
    pairs = list(S.get('pairs', [])); rnd.shuffle(pairs)
    R, P = [], []
    for k, it in enumerate(rate):
        iid = 'r%02d' % (k + 1)
        R.append({'id': iid, 'man': clip(man=it['fn']), 'ours': clip(os.path.join(REN, '%s_%s.mp3' % (it['fn'], it['tag'])))})
        key['rate'][iid] = it
    for k, it in enumerate(pairs):
        iid = 'p%02d' % (k + 1); flip = rnd.random() < 0.5
        a, b = (it['b'], it['a']) if flip else (it['a'], it['b'])
        P.append({'id': iid, 'man': clip(man=it['fn']), 'a': clip(os.path.join(REN, '%s_%s.mp3' % (it['fn'], a))),
                  'b': clip(os.path.join(REN, '%s_%s.mp3' % (it['fn'], b)))})
        key['pairs'][iid] = {'fn': it['fn'], 'A': a, 'B': b}
    json.dump(key, open(os.path.join(out, 'key.json'), 'w'), indent=1)
    html = open(os.path.join(HERE, 'listening_page.html')).read()
    html = html.replace('/*DATA*/', json.dumps({'id': S['id'], 'title': S['title'], 'intro': S['intro'], 'rate': R, 'pairs': P}))
    html = html.replace('<!--TITLE-->', S['title'])
    open(os.path.join(out, 'index.html'), 'w').write(html)
    print('wrote', out, len(R), 'ratings', len(P), 'pairs', n[0], 'clips')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
