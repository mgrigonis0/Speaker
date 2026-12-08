"""d110 screen: our man's held vowels (see, saw, so at 196 Hz, 1.6 s) under one setting -> flicker and |coupling| by
1/3 octave, against the real men's per-singer medians (timbre.pkl). Minutes per setting, before any full bench.
    python3 -I d110_screen.py BODY TAG [K=V ...]"""
import os, sys, subprocess, pickle, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype'); sys.path.insert(0, HERE)
import d110_timbre as T
body, tag = sys.argv[1], sys.argv[2]; env = dict(a.split('=', 1) for a in sys.argv[3:])
midi = int(float(os.environ.get('D110_MIDI', 55 if body == 'male' else 64)))
CODE = ("import sys, numpy as np; sys.path.insert(0, '.'); import cfg, voice\n"
        "out = {}\nfor w in ('see', 'saw', 'so'):\n    y, sr, a, M = voice.sing(w, [(%d, 1.6)]); out[w] = np.asarray(y, float)\n"
        "np.savez(sys.argv[1], **out)") % midi
fn = '/tmp/d110s_%s_%s.npz' % (body, tag)
subprocess.run([sys.executable, '-c', CODE, fn], cwd=PROTO, env=dict(os.environ, V2_BODY=body, **env), check=True, capture_output=True)
D = np.load(fn); rows = []
sys.path.insert(0, PROTO); import pitch_ac
for w in D.files:
    y = D[w] / (np.abs(D[w]).max() + 1e-9); y = y[int(0.5 * 44100):int(1.4 * 44100)]
    xs, pf = pitch_ac.to_pitch(y, 44100, 0.005, 70, 900); rows += T.note_rows(y, 0.0, xs, pf)
C = 200 * 2 ** (np.arange(0, 16) / 3); C = C[C < 7000]; band = lambda f: int(np.argmin(np.abs(np.log2(C) - np.log2(f))))
R = pickle.load(open('/home/claude/data/d110/timbre.pkl', 'rb')); sex = 'man' if body == 'male' else 'woman'
out = []
for bi, c in enumerate(C):
    o = [r['flicker'] for r in rows if band(r['f']) == bi]
    per = {}
    for r in R:
        if r['set'] != 'ours' and r['sex'] == sex and band(r['f']) == bi: per.setdefault(r['singer'], []).append(r['flicker'])
    real = [np.median(v) for v in per.values() if len(v) >= 5]
    if o and len(real) >= 4: out.append((c, np.median(o), np.median(real)))
lv = []
for bi, c in enumerate(C):
    o = [r['level'] for r in rows if band(r['f']) == bi]; per = {}
    for r in R:
        if r['set'] == 'real_straight' and r['sex'] == sex and band(r['f']) == bi: per.setdefault(r['singer'], []).append(r['level'])
    real = [np.median(v) for v in per.values() if len(v) >= 5]
    if o and len(real) >= 4: lv.append((c, np.median(o) - np.median(real)))
print('%-10s level ours-real by band:' % tag, ' '.join('%.0f:%+.0f' % x for x in lv), '| mean abs %.1f' % np.mean([abs(d) for c, d in lv]))
print('%-10s flicker ours/real by band:' % tag, ' '.join('%.0f:%.2f/%.2f' % x for x in out),
      '| median ratio %.2f' % np.median([o / r for c, o, r in out]))
