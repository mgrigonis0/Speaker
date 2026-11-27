"""d47 (from d46_listen): listening files, men only. A today's defaults (organic attacks off, d38's note changes) |
B the note changes re-fitted on 4 300 sung changes + fresh starts (SPEAKER_F0SHAPE2, SPEAKER_F0FRESH, the engine-fitted
placement / speed SPEAKER_F0SHAPE2_ADJ)."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'renders', 'listen_d47')
ORG = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd40', 'scoopfit3.json')))['params'] if os.path.exists(
    os.path.join(HERE, '..', 'research', 'runs', 'd40', 'scoopfit3.json')) else None
ORGS = ','.join('%g' % ORG[k] for k in ('PU', 'DU', 'PD', 'DD', 'TAU', 'SW', 'TW')) if ORG else ''
B = {'SPEAKER_F0SHAPE2': '1', 'SPEAKER_F0FRESH': '1', 'SPEAKER_F0SHAPE2_ADJ': '{"t50_0_1": -0.00951029062539055, "dur_0_1": 0.9191661188401198, "t50_0_2": -0.012545247541481785, "dur_0_2": 1.087942624845532, "t50_1_0": -0.014301977700207413, "dur_1_0": 0.6585165564745116, "t50_1_1": -0.011095401736430366, "dur_1_1": 1.0720890214430565, "t50_1_2": -0.004102140965516643, "dur_1_2": 0.9904158407864904}'}
VER = {'A': {}, 'B': B}
VER.update(json.loads(os.environ.get('D40_VER', '{}')))
q = 0.38
LINES = {'home': None, 'mary': None, 'happy': None, 'twinkle': None, 'clementine': None}
SUITE_KEY = {'home': 'm5', 'mary': 'm0', 'happy': 'n6', 'twinkle': 'n1', 'clementine': 'm3'}
ONE = r'''
import os, sys, json, numpy as np
sys.path.insert(0, %r); os.environ.setdefault('SUITE_SET', '3')
import line_probe as LP, asr_suite as S
key, text, notes, out, shift = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]), sys.argv[4], float(sys.argv[5])
if key in S.SUITE: text, notes = S.SUITE[key]
y, fs, art = LP.render_ours(text, [(m + shift, d) for m, d in notes])
np.save(out, np.nan_to_num(np.asarray(y, float))); print(fs)
''' % HERE


def render(env, key, text, notes, shift, out):
    e = dict(os.environ); e.update(env)
    r = subprocess.run([sys.executable, '-c', ONE, key, text or '', json.dumps(notes or []), out, str(shift)], env=e, capture_output=True, text=True, cwd=HERE)
    if r.returncode: print(r.stderr[-600:]); raise SystemExit(1)
    return float(r.stdout.strip().split()[-1])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    voices = sys.argv[1:] or ['men', 'soprano']
    for vn in voices:
        vb = {'V2_VOICE': '1'} if vn == 'soprano' else {}
        for ln, spec in LINES.items():
            key = SUITE_KEY.get(ln, 'x'); text, notes = spec if spec else (None, None)
            shift = (15 if key in SUITE_KEY.values() else 12) if vn == 'soprano' else 0
            parts = []; fs = 44100
            for tag, env in VER.items():
                p = os.path.join(OUT, '_%s_%s_%s' % (vn, ln, tag))
                if not os.path.exists(p + '.npy'): fs = render(dict(vb, **env), key, text, notes, shift, p)
                y = np.load(p + '.npy'); y = y / (np.abs(y).max() + 1e-9) * 0.89
                parts += [y, np.zeros(int(0.8 * fs))]
                wavfile.write(p + '.wav', int(fs), (y * 32767).astype(np.int16))
            x = np.concatenate(parts); w = os.path.join(OUT, '%s_%s_%s.wav' % (ln, vn, '_'.join(VER)))
            wavfile.write(w, int(fs), (x * 32767).astype(np.int16))
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3']); os.remove(w)
            print('wrote', os.path.basename(w[:-4] + '.mp3'), flush=True)
