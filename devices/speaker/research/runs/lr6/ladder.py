"""lr6 blind ladders (the Row start line). Each step renders in its own process with its settings; letters shuffled,
the key kept beside them.
    python3 -I ladder.py stops   -> blind6/stops_A-D.wav (the man, 1 s, the woman): her give-way volume and the t hold
    python3 -I ladder.py vowels  -> blind6/woman_vowels_A-D.wav (the woman): lr5's learned vowels, the stops fix on in all"""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
FULL = {'V2_EXP_F': '5', 'SPEAKER_HOLD_STOP_VL': '0.06'}
STEPS = {'stops': [('today', {}), ('1/3', {'V2_EXP_F': '3.67', 'SPEAKER_HOLD_STOP_VL': '0.098'}),
                   ('2/3', {'V2_EXP_F': '4.33', 'SPEAKER_HOLD_STOP_VL': '0.079'}), ('full', FULL)],
         'vowels': [('today' if k == '0' else 'LEARNV_K ' + k,
                     dict(FULL, **({} if k == '0' else {'SPEAKER_LEARNV': os.path.join(HERE, '..', 'lr5', 'her_vowels_l1.pkl'), 'SPEAKER_LEARNV_K': k})))
                    for k in ('0', '0.33', '0.67', '1.0')]}

def render(env, body, fn):
    subprocess.run([sys.executable, os.path.join(HERE, 'render_line.py')], cwd=PROTO, check=True, capture_output=True,
                   env=dict({k: v for k, v in os.environ.items() if not k.startswith(('SPEAKER_LEARNV', 'V2_EXP_F', 'SPEAKER_HOLD'))}, V2_BODY=body, OUT=fn, **env))
    y = np.load(fn); return y / (np.abs(y).max() + 1e-9) * 0.8

which = sys.argv[1]; steps = STEPS[which]; out = os.path.join(HERE, 'blind6'); os.makedirs(out, exist_ok=True)
order = np.random.default_rng(int.from_bytes(os.urandom(4), 'little')).permutation(len(steps))
name = 'stops' if which == 'stops' else 'woman_vowels'; key = {}
from concurrent.futures import ThreadPoolExecutor
def job(i):
    tag, env = steps[i]
    f = render(env, 'female', '/tmp/lr6_%s_%d_f.npy' % (which, i))
    if which == 'stops':
        f = np.r_[render(env, 'male', '/tmp/lr6_%s_%d_m.npy' % (which, i)), np.zeros(44100), f]
    return i, f
with ThreadPoolExecutor(4) as ex:
    res = dict(ex.map(job, range(len(steps))))
for slot, i in enumerate(order):
    fn = '%s_%s.wav' % (name, 'ABCD'[slot]); key[fn] = steps[i][0] + ('' if which == 'stops' else ' (stops fix on)')
    wavfile.write(os.path.join(out, fn), 44100, (res[i] * 32767).astype(np.int16))
json.dump(key, open(os.path.join(HERE, 'blind6_%s_key.json' % which), 'w'), indent=1)
print('written', sorted(key))
