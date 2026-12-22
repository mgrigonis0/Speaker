"""wd1: how deep the voice's high band (2-4, 4-8, 8-12 kHz) falls between two glottal pulses, in held vowels: 95th minus 5th percentile of
its 0.7 ms envelope inside 30 ms frames, dB; by note (below / above 160 Hz for men, 320 women). buzz.py -> real singers' Row vs ours"""
import sys, os, json, glob
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
import pyworld as pw
BD = [(1000, 2000), (2000, 4000), (4000, 8000), (8000, 12000)]
def read(y, sr, spans):
    f0, t = pw.harvest(y[::4].astype(float) if sr > 40000 else y, sr // 4 if sr > 40000 else sr, 60, 700); out = []; E = []
    for lo, hi in BD:
        h = sosfiltfilt(butter(4, [lo, hi], 'band', fs=sr, output='sos'), y) ** 2; n = int(.0007 * sr); E.append(10 * np.log10(np.convolve(h, np.hanning(n) / np.hanning(n).sum(), 'same') + 1e-12))
    w = int(.03 * sr)
    for a, b in spans:
        for c in np.arange(a + .05, b - .05, .02):
            i = int(c * sr); f = f0[min(len(f0) - 1, int(c / .005))]
            if f > 0 and i + w < len(y): out.append([f] + [np.percentile(e[i:i + w], 95) - np.percentile(e[i:i + w], 5) for e in E] + [np.median(e[i:i + w]) - np.median(E[0][i:i + w]) for e in E[1:]])
    return np.array(out).reshape(-1, 1 + 4 + 3)
def show(n, R, sx):
    R = np.vstack(R); s = 165 if sx == 'male' else 330
    for nm, m in (('low', R[:, 0] < s), ('high', R[:, 0] >= s)):
        if m.sum() > 5: print('%-22s %-4s n %4d  depth 1-2 / 2-4 / 4-8 / 8-12 kHz: %s | level re 1-2: %s' % (n, nm, m.sum(), ' '.join('%5.1f' % x for x in np.median(R[m, 1:5], 0)), ' '.join('%6.1f' % x for x in np.median(R[m, 5:], 0))), flush=True)
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
if __name__ == '__main__':
    for sx in ('male', 'female'):
        R = []
        for j in sorted(glob.glob('/home/claude/data/d105/vs_%s*_straight.json' % sx)):
            if 'male9' in j and sx == 'male': continue                     # sings an octave up
            d = json.load(open(j)); sr, y = wavfile.read(d['take']['f']); R.append(read(y / 32768., sr, [(q[2], q[3]) for q in d['phrases'][0]['ph'] if q[0] in VOW and q[3] - q[2] > .15]))
        show('real ' + sx, R, sx)
    from phones import AL, ph_of, ALL
    from scipy.signal import resample_poly
    for tag in sys.argv[1:]:
        for sx in ('male', 'female'):
            R = []
            for f in glob.glob('/home/claude/data/wd1_%s/%s_*.wav' % (tag, sx)):
                k = os.path.basename(f)[:-4].split('_')[1]; sr, y = wavfile.read(f); y = y / 32768.
                R.append(read(y, sr, [(q[1], q[2]) for q in AL.align(resample_poly(y, 16000, sr), ph_of(ALL[k] if k in ALL else 'row row row your boat gently down the stream')) if q[0] in VOW and q[2] - q[1] > .15]))
            show(tag + ' ' + sx, R, sx)
