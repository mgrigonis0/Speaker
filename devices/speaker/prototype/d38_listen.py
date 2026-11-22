"""d38: listening files. For each voice and line: A (defaults) | B (+ pitch change on the consonant, SPEAKER_F0SHAPE) |
C (B + velum closes into the w/l after a nasal, SPEAKER_VPSON, + sung w length 145 ms, SPEAKER_WHOLD), 0.8 s apart.
Each version renders in its own process (the switches are read at import)."""
import os, sys, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'renders', 'listen_d38')
VER = {'A': {}, 'B': {'SPEAKER_F0SHAPE': '1'}, 'C': {'SPEAKER_F0SHAPE': '1', 'SPEAKER_VPSON': '1', 'SPEAKER_WHOLD': '0.145'}}
VOICE = {'men': {}, 'soprano': {'V2_VOICE': '1', 'SUITE_SHIFT': '15'}}
LINES = {'words': 'n5', 'mary': 'm0'}
one = """
import os, sys, numpy as np; sys.path.insert(0, %r)
os.environ['SUITE_SET'] = '3'
import asr_suite as S, line_probe as LP
from scipy.io import wavfile
T_, N_ = S.SUITE[%r]; sh = float(os.environ.get('SUITE_SHIFT', '0'))
y, fs, art = LP.render_ours(T_, [(m + sh, d) for m, d in N_]); x = np.nan_to_num(np.asarray(y, float))
wavfile.write(%r, int(fs), (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
"""
for vn, venv in VOICE.items():
    for ln, key in LINES.items():
        parts = []
        for tag, env in VER.items():
            fn = os.path.join(OUT, f'_{vn}_{ln}_{tag}.wav')
            if not os.path.exists(fn):
                e = dict(os.environ); e.update(venv); e.update(env)
                subprocess.run([sys.executable, '-c', one % (HERE, key, fn)], env=e, check=True, capture_output=True)
            sr, x = wavfile.read(fn); parts += [x.astype(float), np.zeros(int(0.8 * sr))]
        y = np.concatenate(parts[:-1]); y = y / np.abs(y).max() * 0.89
        w = os.path.join(OUT, f'{ln}_{vn}_A_B_C.wav'); wavfile.write(w, sr, (y * 32767).astype(np.int16))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '160k', w[:-4] + '.mp3'], check=True); os.remove(w)
        print('wrote', w[:-4] + '.mp3', flush=True)
