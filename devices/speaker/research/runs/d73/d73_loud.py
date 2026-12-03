"""d73: the user's line, level per vowel (dB re the line's median vowel) at the default jaw and with the Jaw knob up"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
CODE = r'''
import sys, os, json, numpy as np
sys.path.insert(0, os.getcwd())
import cfg, v2, voice, lyrics as LY, score as SC
text = "dance music christmas party"; notes = json.loads(os.environ.get("D73_NOTES", "[[55, 0.4], [50, 0.4], [52, 0.4], [47, 0.4], [48, 0.4], [50, 0.4], [55, 0.8]]"))
art = SC.build(LY.parse(text, notes), v2.CPS)
y, sr, a2, M = voice.sing(text, notes); y = np.asarray(y, float)
vt = art['vowel_targets']; ev = sorted([e[2] for e in art['events']] + [t for t, v in vt]); tot = sum(d for m, d in notes)
out = []
for i, (t0, v) in enumerate(vt):
    t1 = min([s for s in ev if s > t0 + 1e-6] + [tot]); q = 0.2 * (t1 - t0)
    s = y[int((t0 + q) * sr): int((t1 - q) * sr)]
    out.append((v, notes[i][0], round(10 * np.log10(np.mean(s ** 2)), 2)))
med = np.median([o[2] for o in out])
print(json.dumps([(v, m, round(d - med, 1)) for v, m, d in out]))
'''
USER = '[[50, 0.4], [41, 0.4], [38, 0.4], [43, 0.4], [45, 0.4], [48, 0.4], [55, 1.0]]'   # the user's take (cb05657d), its pitches
for env in ({}, {'SPEAKER_SINGJAW': '0.5'}, {'SPEAKER_SINGJAW': '1.0'}, {'SPEAKER_BREATH_P': '12'}, {'D73_NOTES': USER}, {'D73_NOTES': USER, 'SPEAKER_SINGJAW': '1.0'}):
    p = subprocess.run([sys.executable, '-c', CODE], cwd=PROTO, env=dict(os.environ, **env), capture_output=True, text=True)
    print(json.dumps(env)[:90] if env else 'defaults', p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr[-500:])
