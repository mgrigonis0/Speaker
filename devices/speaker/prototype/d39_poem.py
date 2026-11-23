"""d39: "A butterfly flew" (user's poem) sung in C# minor, one line per phrase, joined with breath gaps.
python3 d39_poem.py men|soprano  (settings from the environment; the user's choice: sets/D39.env = E)"""
import os, sys, subprocess, json, numpy as np
from scipy.io import wavfile
q = 0.38
LINES = [  # (text, [(midi for the men, beats of q)], gap after s)
 ("A butterfly flew",                 [(56,1),(61,1),(59,1),(56,1.5),(52,3)], 0.35),
 ("Had I honored its spell",          [(54,1),(56,1),(57,1.5),(56,1),(54,1),(56,3)], 0.7),
 ("Wing grew white",                  [(61,1.5),(59,1.5),(56,3)], 0.35),
 ("And charred another by sun foreign", [(52,1),(54,1.5),(56,1),(57,1),(56,1),(54,1),(52,1.5),(51,1),(49,3)], 0.35),
 ("Some alluring candlelight",        [(56,1),(57,1),(59,1.5),(57,1),(56,1.5),(54,1),(56,3)], 0.7),
 ("But never scarred",                [(61,1),(64,1.5),(63,1),(61,4)], 0.35),
 ("Had it different decor",           [(54,1),(56,1),(57,1.5),(56,1),(54,1),(52,1),(51,3)], 0.7),
 ("Had I soared past its spell",      [(49,1),(52,1),(56,2),(57,1),(59,1),(60,3)], 0.35),
 ("Fare you well I barely bid my",    [(61,1.5),(59,1),(56,2),(57,1),(56,1),(54,1),(52,1),(51,2)], 0.3),
 ("Ever clueless butterfly",          [(52,1),(54,1),(56,1.5),(54,1),(52,1),(51,1),(49,5)], 0.0)]
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'renders', 'poem')
ONE = r'''
import sys, json, numpy as np
sys.path.insert(0, %r)
import line_probe as LP
from scipy.io import wavfile
t, n, out = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3]
y, fs, art = LP.render_ours(t, [tuple(x) for x in n])
y = np.nan_to_num(np.asarray(y, float)); np.save(out, y); print(fs)
''' % HERE
if __name__ == '__main__':
    voice = sys.argv[1]; shift = 12 if voice == 'soprano' else 0
    env = dict(os.environ)
    if voice == 'soprano': env['V2_VOICE'] = '1'
    parts = []; fs = None
    for k, (t, notes, gap) in enumerate(LINES):
        n = [(m + shift, b * q) for m, b in notes]
        p = os.path.join(OUT, '_%s_%02d' % (voice, k))
        r = subprocess.run([sys.executable, '-c', ONE, t, json.dumps(n), p], env=env, capture_output=True, text=True, cwd=HERE)
        fs = float(r.stdout.strip().split()[-1]); y = np.load(p + '.npy')
        a = np.abs(y); th = a.max() * 10 ** (-50 / 20); nz = np.where(a > th)[0]
        y = y[max(nz[0] - int(0.02 * fs), 0):min(nz[-1] + int(0.05 * fs), len(y))]
        f = int(0.01 * fs); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        parts += [y, np.zeros(int(gap * fs))]; print(voice, k, t, '%.2f s' % (len(y) / fs), flush=True)
    x = np.concatenate([np.zeros(int(0.3 * fs))] + parts + [np.zeros(int(0.5 * fs))]); x = x / np.abs(x).max() * 0.89
    w = os.path.join(OUT, 'butterfly_%s.wav' % voice); wavfile.write(w, int(fs), (x * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-b:a', '192k', w[:-4] + '.mp3'])
    print('wrote', w[:-4] + '.mp3')
