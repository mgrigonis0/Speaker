"""d100: darts (the user's idea, 2026-12-05): preference-guided random search by ear, within physical ranges, on the
numbers nobody has measured. Each round renders today and four random tries (man | woman, the same notes); the user
names the best; the next round throws around it with a smaller spread (fixed seeds; 1-2 numbers moved per try after
round 1, as the rulebook's random search).
    python3 -I d100_darts.py new        -> listen/r<N>_today.wav, listen/r<N>_dart<1-4>.wav, state in darts.json
    python3 -I d100_darts.py pick K     -> K = 0 (today) or 1-4: recorded, centre moves there, spread x0.6"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd79'))
ST = os.path.join(HERE, 'darts.json')
# name: (env, low, high, today, what)
P = {'lardrop': ('V2_LARDROP_F', 0.0, 0.8, 0.0, 'her larynx lowering for singing, cm (0 .. the men\'s 0.8)'),
     'rndlar': ('SPEAKER_RNDLAR', 0.5, 2.0, 1.0, 'larynx lowering per cm of lip protrusion (both voices)')}
TEXT = "who knew she would sing a song so sweet and low"
NOTES = [[m - 7, d] for m, d in [[60, .4], [62, .4], [64, .4], [65, .5], [64, .4], [62, .4], [60, .5], [62, .4], [64, .5], [62, .4], [60, 1.4]]]


def load():
    return json.load(open(ST)) if os.path.exists(ST) else dict(round=0, centre={k: v[3] for k, v in P.items()}, spread=1.0, history=[])


def render(vals, fn):
    import d79_listen as L
    from scipy.io import wavfile
    L.TEXT = TEXT; L.NOTES = NOTES; ex = {P[k][0]: '%g' % v for k, v in vals.items()}
    a, sr = L.sing(dict(os.environ, V2_BODY='male', **ex), '/tmp/d100m.npy'); b, _ = L.sing(dict(os.environ, V2_BODY='female', **ex), '/tmp/d100f.npy')
    y = np.concatenate([a / np.abs(a).max(), np.zeros(int(0.6 * sr)), b / np.abs(b).max()]) * 0.5
    wavfile.write(fn, sr, (y * 32767).astype(np.int16))


if __name__ == '__main__':
    s = load()
    if sys.argv[1] == 'new':
        r = s['round'] + 1; rng = np.random.default_rng(1000 + r); keys = list(P); tries = []
        for i in range(4):
            v = dict(s['centre'])
            if r == 1:     # spread over the whole box: one try per quarter of each range (a Latin square)
                for j, k in enumerate(keys):
                    lo, hi = P[k][1], P[k][2]; q = [(i + 0.5) / 4, ((i * 3 + 1) % 4 + 0.5) / 4][j % 2]
                    v[k] = round(lo + (hi - lo) * float(np.clip(q + rng.uniform(-0.1, 0.1), 0, 1)), 3)
            else:
                for k in rng.choice(keys, size=int(rng.integers(1, len(keys) + 1)), replace=False):
                    lo, hi = P[k][1], P[k][2]
                    v[k] = round(float(np.clip(v[k] + rng.normal(0, 0.35 * s['spread'] * (hi - lo)), lo, hi)), 3)
            tries.append(v)
        render(s['centre'], os.path.join(HERE, 'listen', 'r%d_today.wav' % r))
        for i, v in enumerate(tries): render(v, os.path.join(HERE, 'listen', 'r%d_dart%d.wav' % (r, i + 1)))
        s['round'] = r; s['history'].append(dict(round=r, today=dict(s['centre']), tries=tries, pick=None))
        json.dump(s, open(ST, 'w'), indent=1)
        print('round', r, 'today', s['centre']); [print('dart%d' % (i + 1), v) for i, v in enumerate(tries)]
    elif sys.argv[1] == 'pick':
        k = int(sys.argv[2]); h = s['history'][-1]; h['pick'] = k; h['words'] = ' '.join(sys.argv[3:])
        if k > 0: s['centre'] = dict(h['tries'][k - 1])
        s['spread'] *= 0.6; json.dump(s, open(ST, 'w'), indent=1); print('centre', s['centre'], 'spread', s['spread'])
