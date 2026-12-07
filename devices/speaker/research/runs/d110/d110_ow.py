"""d110: screen the held "row" (OW, the Row song's commonest vowel) under settings: partial levels re the strongest by
band, ours minus the real singers' OW on the Row bench (straight takes, same song), at the voice's bench pitch.
    python3 -I d110_ow.py BODY TAG [K=V ...]"""
import os, sys, subprocess, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype'); sys.path.insert(0, HERE); sys.path.insert(0, PROTO)
import d110_timbre as T
body, tag = sys.argv[1], sys.argv[2]; env = dict(a.split('=', 1) for a in sys.argv[3:]); sex = 'man' if body == 'male' else 'woman'
R = pickle.load(open('/home/claude/data/d110/timbre.pkl', 'rb'))
f0s = [r['f'] for r in R if r['set'] == 'real_straight' and r['sex'] == sex and r['k'] == 1 and r['vowel'] == 'OW']
midi = float(os.environ.get('D110_MIDI', 69 + 12 * np.log2(np.median(f0s) / 440)))
CODE = "import sys, numpy as np; sys.path.insert(0, '.'); import cfg, voice; y, sr, a, M = voice.sing('row', [(%.2f, 1.6)]); np.save(sys.argv[1], np.asarray(y, float))" % midi
fn = '/tmp/d110ow_%s_%s.npy' % (body, tag)
subprocess.run([sys.executable, '-c', CODE, fn], cwd=PROTO, env=dict(os.environ, V2_BODY=body, **env), check=True, capture_output=True)
import pitch_ac
y = np.load(fn); y = y / np.abs(y).max(); y = y[int(0.5 * 44100):int(1.4 * 44100)]
xs, pf = pitch_ac.to_pitch(y, 44100, 0.005, 70, 900); rows = T.note_rows(y, 0.0, xs, pf)
C = [300, 500, 800, 1000, 1300, 1600, 2000, 2500, 3200, 4000]; out = []
for c in C:
    o = [r['level'] for r in rows if abs(np.log2(r['f'] / c)) < 1 / 6]; per = {}
    for r in R:
        if r['set'] == 'real_straight' and r['sex'] == sex and r['vowel'] == 'OW' and abs(np.log2(r['f'] / c)) < 1 / 6: per.setdefault(r['singer'], []).append(r['level'])
    real = [np.median(v) for v in per.values() if len(v) >= 2]
    out.append(np.median(o) - np.median(real) if o and len(real) >= 3 else np.nan)
print('%-12s %s OW at %.1f: ours-real' % (tag, body, midi), ' '.join('%d:%+.0f' % (c, d) for c, d in zip(C, out)), '| mean abs %.1f' % np.nanmean(np.abs(out)))
