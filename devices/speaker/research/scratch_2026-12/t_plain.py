import sys, json, numpy as np, subprocess, os
sys.path.insert(0, '/home/claude/speaker/devices/speaker/prototype')
from scipy.io import wavfile
import asr
HERE = '/home/claude/speaker/devices/speaker/research/runs/d104'
for n, body in (('m1M', 'male'), ('w4F', 'female')):
    j = json.load(open('/tmp/d104_%s.json' % n)); t = j['text']
    med = float(np.median([m for m, d in j['notes']]))
    for tag, notes, f0 in (('forced', j['notes'], j['f0']), ('notes_only', j['notes'], None), ('plain', [[round(med), 0.45] for _ in j['notes']], None)):
        jf = '/tmp/p_%s_%s.json' % (n, tag); of = jf.replace('.json', '.npz')
        json.dump(dict(text=t, notes=notes, f0=f0), open(jf, 'w'))
        subprocess.run([sys.executable, HERE + '/d104_render.py', jf, of], cwd='/home/claude/speaker/devices/speaker/prototype', env=dict(os.environ, V2_BODY=body), capture_output=True)
        y = np.load(of)['y']; y = y / np.abs(y).max() * 0.8; wf = jf.replace('.json', '.wav')
        wavfile.write(wf, 44100, (y * 32767).astype(np.int16))
        h = asr.transcribe(wf); print(n, tag, '%.2f' % asr.accuracy(t, h), '|', h, flush=True)
