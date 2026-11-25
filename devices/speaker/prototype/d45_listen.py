"""d45 (from d43_listen): listening files, men only. A today's defaults | B the d45 batch: sonorants after voiceless
consonants voiced (SPEAKER_SONVOICE, SPEAKER_GL_READD 0.03), the h between voiced sounds as breathy voice (V2_PGAP 0.1,
SPEAKER_H_ADDV 0.8), the velum's contact margin (SPEAKER_VPMARGIN 0.2); with the gap, the z's and the initial h's
openings refitted (SPEAKER_VFRIC_ADD 0.83, SPEAKER_H_ADD 0.75)."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'renders', 'listen_d45')
ORG = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd40', 'scoopfit3.json')))['params'] if os.path.exists(
    os.path.join(HERE, '..', 'research', 'runs', 'd40', 'scoopfit3.json')) else None
ORGS = ','.join('%g' % ORG[k] for k in ('PU', 'DU', 'PD', 'DD', 'TAU', 'SW', 'TW')) if ORG else ''
B = {'SPEAKER_SONVOICE': '1', 'SPEAKER_GL_READD': '0.03', 'V2_PGAP': '0.1', 'SPEAKER_H_ADDV': '0.8', 'SPEAKER_VPMARGIN': '0.2',
     'SPEAKER_VFRIC_ADD': '0.83', 'SPEAKER_H_ADD': '0.75'}
VER = {'A': {}, 'B': B}
VER.update(json.loads(os.environ.get('D40_VER', '{}')))
q = 0.38
LINES = {'home': None, 'mary': None, 'coat': None, 'twinkle': None, 'swing': None}
SUITE_KEY = {'home': 'm5', 'mary': 'm0', 'coat': 'coat', 'twinkle': 'n1', 'swing': 'm4'}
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
