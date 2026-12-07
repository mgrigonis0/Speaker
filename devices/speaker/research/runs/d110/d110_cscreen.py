"""d110 consonant screen: our "a bay, a day, a gay, a bee, a dee" (G3 / E4 eighths) under settings: for each b / d / g
(plan events), ms from its release until 0.7-2.5 kHz is within 3 dB of the vowel's held level (the d108 bench's late
vowel: ours 50-100 ms, real 10-25), and for l / m / r in "a lay, a may, a ray" the time 0.7-2.5 kHz stays > 10 dB under
the vowels around (the acoustic length: ours ~2x real).   python3 -I d110_cscreen.py BODY TAG [K=V ...]"""
import os, sys, subprocess, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
body, tag = sys.argv[1], sys.argv[2]; env = dict(a.split('=', 1) for a in sys.argv[3:]); m0 = 55 if body == 'male' else 64
LINES = {'stops': os.environ.get('D110_STOPS', 'a bay a day a gay a bee a dee'), 'sons': 'a lay a may a ray a lee a mee'}
CODE = ("import sys, json, numpy as np; sys.path.insert(0, '.'); import cfg, voice, v2\nout = {}\n"
        "for nm, t in json.loads(sys.argv[2]).items():\n"
        "    n = len(t.split()); y, sr, a, M = voice.sing(t, [(%d, 0.45)] * n)\n"
        "    off = len(y) / sr - len(a['lens']) / v2.CPS\n"
        "    out[nm] = dict(y=np.asarray(y, float).tolist(), ev=[[e[1], float(e[2]) + off, float(e[3]) + off] for e in a['events']])\n"
        "json.dump(out, open(sys.argv[1], 'w'))") % m0
fn = '/tmp/d110c_%s_%s.json' % (body, tag)
subprocess.run([sys.executable, '-c', CODE, fn, json.dumps(LINES)], cwd=PROTO, env=dict(os.environ, V2_BODY=body, **env), check=True, capture_output=True)
D = json.load(open(fn)); sr = 44100; hop = 220
def lv(y):
    n = 1024; fr = np.fft.rfftfreq(n, 1 / sr); m = (fr >= 700) & (fr <= 2500); out = []
    for i in range(0, len(y) - n, hop): out.append(10 * np.log10((np.abs(np.fft.rfft(y[i:i + n] * np.hanning(n))) ** 2)[m].sum() + 1e-12))
    return np.array(out)
res = {}
y = np.array(D['stops']['y']); L = lv(y); t = (np.arange(len(L)) * hop + 512) / sr
arr = []
for ph, a, b in D['stops']['ev']:
    if ph not in ('b', 'd', 'g'): continue
    held = np.median(L[(t > b + 0.15) & (t < b + 0.3)]); k = np.where((t > b) & (L >= held - 3))[0]
    if len(k): arr.append((ph, (t[k[0]] - b) * 1000))
y = np.array(D['sons']['y']); L = lv(y); t = (np.arange(len(L)) * hop + 512) / sr
dur = []
for ph, a, b in D['sons']['ev']:
    if ph not in ('l', 'm', 'r'): continue
    ref = np.median(np.r_[L[(t > a - 0.2) & (t < a - 0.08)], L[(t > b + 0.1) & (t < b + 0.25)]])
    w = (t > a - 0.15) & (t < b + 0.15); dur.append((ph, float(np.sum(L[w] < ref - 10) * hop / sr * 1000)))
print('%-10s %s  vowel after b/d/g arrives (ms): %s   l/m/r dip > 10 dB (ms): %s' % (tag, body, ' '.join('%s%.0f' % x for x in arr), ' '.join('%s%.0f' % x for x in dur)))
