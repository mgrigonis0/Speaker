"""d34: one line in every voice type of voices.json, at the type's middle note (the line's median note moved there):
Whisper word accuracy + wav. python3 voices_demo.py [line from asr_suite, default n3] [voices,...] [--shift st]
-> renders/voices/<line>_<voice>.wav, research/runs/d34/voices_<line>.json"""
import os, sys, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(HERE, 'voices.json')))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
line = args[0] if args else 'n3'
names = args[1].split(',') if len(args) > 1 else [k for k in V if not k.startswith('_')]
shift = float(sys.argv[sys.argv.index('--shift') + 1]) if '--shift' in sys.argv else 0.0
OUT = os.path.join(HERE, '..', 'renders', 'voices'); os.makedirs(OUT, exist_ok=True)
code = r'''
import os, sys, json; sys.path.insert(0, %r)
import numpy as np, line_probe as LP, asr_suite as A, asr
from scipy.io import wavfile
T, N = A.SUITE[%r]; med = float(np.median([m for m, d in N])); p = %r
NN = [(m + (p - med), d) for m, d in N]
y, fs, art = LP.render_ours(T, NN); x = np.nan_to_num(np.asarray(y, float))
wavfile.write(%r, int(fs), (x / (np.abs(x).max() + 1e-9) * 0.89 * 32767).astype(np.int16))
hyp = asr.transcribe(%r); print(json.dumps(dict(acc=round(asr.accuracy(T, hyp), 2), hyp=hyp)))
'''
res = {}
for v in names:
    p = V[v]['mid'] + shift; fn = os.path.join(OUT, '%s_%s.wav' % (line, v))
    env = dict(os.environ, V2_VOICE=V[v]['V2_VOICE'])
    r = subprocess.run([sys.executable, '-c', code % (HERE, line, p, fn, fn)], env=env, capture_output=True, text=True)
    try: res[v] = dict(json.loads(r.stdout.strip().splitlines()[-1]), midi=p, s=V[v]['V2_VOICE'])
    except Exception: res[v] = dict(err=r.stderr[-300:])
    print(v, res[v], flush=True)
os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd34'), exist_ok=True)
json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd34', 'voices_%s.json' % line), 'w'), indent=1)
