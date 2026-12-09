"""lr7 blind ladders, the woman alone on the Row start line (lr6/render_line.py); letters shuffled, key beside them.
    python3 -I ladder.py clarity | vowels   (squeak: built, then withdrawn)  -> blind7/woman_<name>_A-D.wav, blind7_<name>_key.json"""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
LINE = os.path.join(HERE, '..', 'lr6', 'render_line.py'); LV = os.path.join(HERE, '..', 'lr5', 'her_vowels_l1.pkl')
ZH = {}      # no zh change: the 'squeak' was the pitch tracker (her folds hold 244-250 Hz through the zh)
FULL = dict(ZH, V2_PIRI_X='2.5')
STEPS = {'clarity': [('today 2.0 cm', dict(ZH))] + [('V2_PIRI_X %s' % x, dict(ZH, V2_PIRI_X=x)) for x in ('2.17', '2.33', '2.5')],
         'squeak': [('today 0.83', {})] + [('SPEAKER_ZH_ADD_F %s' % x, {'SPEAKER_ZH_ADD_F': x}) for x in ('0.86', '0.90', '0.93')],
         'vowels': [('today' if k == '0' else 'LEARNV_K ' + k, dict(FULL, **({} if k == '0' else {'SPEAKER_LEARNV': LV, 'SPEAKER_LEARNV_K': k})))
                    for k in ('0', '0.33', '0.67', '1.0')]}
DROP = ('SPEAKER_LEARNV', 'V2_PIRI_X', 'SPEAKER_ZH_ADD')
which = sys.argv[1]; steps = STEPS[which]; out = os.path.join(HERE, 'blind7'); os.makedirs(out, exist_ok=True)
def job(i):
    fn = '/tmp/lr7_%s_%d.npy' % (which, i)
    env = dict({k: v for k, v in os.environ.items() if not k.startswith(DROP)}, V2_BODY='female', OUT=fn, **steps[i][1])
    subprocess.run([sys.executable, LINE], cwd=PROTO, env=env, check=True, capture_output=True)
    y = np.load(fn); return i, y / (np.abs(y).max() + 1e-9) * 0.8
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex: res = dict(ex.map(job, range(4)))
order = np.random.default_rng(int.from_bytes(os.urandom(4), 'little')).permutation(4); key = {}
for slot, i in enumerate(order):
    fn = 'woman_%s_%s.wav' % (which, 'ABCD'[slot]); key[fn] = steps[i][0] + {'vowels': ' (clarity 2.5 on)', 'clarity': '', 'squeak': ''}[which]
    wavfile.write(os.path.join(out, fn), 44100, (res[i] * 32767).astype(np.int16))
json.dump(key, open(os.path.join(HERE, 'blind7_%s_key.json' % which), 'w'), indent=1); print(which, 'written')
