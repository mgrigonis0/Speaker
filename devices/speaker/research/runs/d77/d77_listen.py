"""d77: listening pairs, today | 0.6 s | candidate (each in a fresh process with its settings): the user's line
("dance music christmas party" on his pitches) and the first two lines of Row row row.
    python3 -I d77_listen.py NAME 'R_LIGHT=..,Y_CARRY=..,YHOLD_K=..,R_IN=..,R_OUT=..,Y_TR=..'"""
import json, os, subprocess, sys
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
LINES = {'userline': ("dance music christmas party", [(50, .4), (41, .4), (38, .4), (43, .4), (45, .4), (48, .4), (55, 1.0)]),
         'row': ("row row row your boat", [(48, 1), (48, 1), (48, .75), (50, .25), (52, 1.6)]),
         'stream': ("gent{ˈdʒɛn} ly{tli} down the stream", [(52, .75), (50, .25), (52, .75), (53, .25), (55, 2)])}
CODE = ("import sys, json, numpy as np; sys.path.insert(0, '.'); import cfg, voice; t, n = json.loads(sys.argv[1]); "
        "y, sr, a, M = voice.sing(t, [tuple(x) for x in n]); np.save(sys.argv[2], np.asarray(y, float)); print(sr)")


def sing(text, notes, env, out):
    r = subprocess.run([sys.executable, '-c', CODE, json.dumps([text, notes]), out], cwd=PROTO, env=env, capture_output=True, text=True)
    return np.load(out), int(r.stdout.strip().splitlines()[-1])


if __name__ == '__main__':
    name = sys.argv[1]; u = {k: float(v) for k, v in (kv.split('=') for kv in sys.argv[2].split(','))}
    e0 = dict(os.environ); e1 = dict(os.environ)
    e1.update(SPEAKER_R_LIGHT=str(u['R_LIGHT']), SPEAKER_Y_CARRY=str(u['Y_CARRY']), SPEAKER_YHOLD_K=str(u['YHOLD_K']),
              SPEAKER_SKIN=json.dumps({'r': [u['R_IN'], u['R_OUT']], 'y': [u['Y_TR'], u['Y_TR']]}))
    os.makedirs(os.path.join(HERE, 'listen'), exist_ok=True)
    for tag, (text, notes) in LINES.items():
        a, sr = sing(text, notes, e0, '/tmp/d77a.npy'); b, _ = sing(text, notes, e1, '/tmp/d77b.npy')
        pk = max(np.abs(a).max(), np.abs(b).max()); y = np.concatenate([a, np.zeros(int(0.6 * sr)), b]) / pk * 0.5
        wavfile.write(os.path.join(HERE, 'listen', '%s_%s.wav' % (tag, name)), sr, (y * 32767).astype(np.int16)); print(tag, flush=True)
