"""d41: (also used by d41_vvofit.py) fit SPEAKER_SKIN (per consonant class: approach x, release x) through the engine to the NUS men's join times
(d41_trans.py medians): render the 22 suite lines with today's settings + SKIN, measure, and move each factor by
(singers / ours)^0.8 (approach from the VC times, release from the CV times; clipped to 0.5-5). Classes with < 5 of our
tokens keep their factor. ITER passes. -> research/runs/d41/skinfit.json (every pass), renders/asr/SKIN<k>/
    python3 d41_skinfit.py ITER"""
import os, sys, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'research', 'runs', 'd41')
S_ = os.path.join(HERE, '..', 'renders', 'asr')
NUS = json.load(open(os.path.join(OUT, 'trans_nus.json')))
CLASSES = ['stop', 'nasal', 'fric', 'l', 'r', 'w', 'y']
ONE = r'''
import os, sys, numpy as np
sys.path.insert(0, %r); os.environ.setdefault('SUITE_SET', '3')
import line_probe as LP, asr_suite as S
from scipy.io import wavfile
k, out = sys.argv[1], sys.argv[2]
T_, N_ = S.SUITE[k]; y, fs, art = LP.render_ours(T_, N_)
y = np.nan_to_num(np.asarray(y, float)); y = y / (np.abs(y).max() + 1e-9) * 0.89
wavfile.write(out, int(fs), (y * 32767).astype(np.int16))
''' % HERE


def render(tag, skin):
    import asr_suite as S
    os.makedirs(os.path.join(S_, tag), exist_ok=True)
    env = dict(os.environ, SPEAKER_SKIN=json.dumps(skin), SUITE_SET='3')
    procs = []
    for k in S.SUITE:
        out = os.path.join(S_, tag, k + '.wav')
        procs.append(subprocess.Popen([sys.executable, '-c', ONE, k, out], env=env, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        while sum(p.poll() is None for p in procs) >= 2:
            procs[[p.poll() is None for p in procs].index(True)].wait()
    for p in procs: p.wait()


def measure(tag, skin):
    env = dict(os.environ, SPEAKER_SKIN=json.dumps(skin), SUITE_SET='3')
    subprocess.run([sys.executable, 'd41_trans.py', 'ours', tag], env=env, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return json.load(open(os.path.join(OUT, 'trans_%s.json' % tag)))


if __name__ == '__main__':
    os.environ.setdefault('SUITE_SET', '3'); sys.path.insert(0, HERE)
    n_it = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    base = json.load(open(os.path.join(OUT, 'trans_D40B.json')))
    skin = {c: [1.0, 1.0] for c in CLASSES}; skin['h'] = [1.0, 1.0]
    hist = []
    ours = base
    for it in range(n_it + 1):
        if it > 0:
            tag = 'SKIN%d' % it; render(tag, skin); ours = measure(tag, skin)
        row = {'skin': json.loads(json.dumps(skin)), 'ours': ours}
        hist.append(row); json.dump(dict(nus=NUS, passes=hist), open(os.path.join(OUT, 'skinfit.json'), 'w'), indent=1)
        print('pass %d' % it, ' '.join('%s cv %s/%s vc %s/%s' % (c, ('%.0f' % ours['cv_' + c][2]) if 'cv_' + c in ours else '-', ('%.0f' % NUS['cv_' + c][2]) if 'cv_' + c in NUS else '-',
              ('%.0f' % ours['vc_' + c][2]) if 'vc_' + c in ours else '-', ('%.0f' % NUS['vc_' + c][2]) if 'vc_' + c in NUS else '-') for c in CLASSES), flush=True)
        if it == n_it: break
        for c in CLASSES:
            for j, key in ((0, 'vc_'), (1, 'cv_')):
                if key + c in ours and key + c in NUS and ours[key + c][0] >= 5:
                    skin[c][j] = float(np.clip(skin[c][j] * (NUS[key + c][2] / max(ours[key + c][2], 5.0)) ** 0.8, 0.5, 5.0))
        print('  -> skin', {c: [round(v, 2) for v in skin[c]] for c in skin}, flush=True)
