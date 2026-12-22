"""wd1: click-like spikes (4-12 kHz, 2 ms, 15 dB over the local median) and the sound each falls in. clicks.py TAG .. [--lines]"""
import sys, os, collections
import numpy as np
A = sys.argv[1:]; sys.argv = ['phones.py', '/nonexistent/*']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import phones as PH
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly
def find(y, sr):
    y = y / (np.sqrt(np.sort((y[:len(y) // 882 * 882].reshape(-1, 882) ** 2).mean(1))[len(y) // 1764:].mean()) + 1e-9) * .09
    h = sosfilt(butter(4, [4000, 12000], 'band', fs=sr, output='sos'), y); n = int(.002 * sr); e = 10 * np.log10((h[:len(h) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-9)
    m = np.array([np.median(e[max(0, i - 10):i + 11]) for i in range(len(e))]); return [(i * .002, e[i] - m[i], e[i]) for i in np.where((e - m > 15) & (e > -65))[0]]
if __name__ == '__main__':
    L = None
    if '--lines' in A: q = A.index('--lines'); L = A[q + 1].split(','); A = A[:q] + A[q + 2:]
    for t in A:
        for sx in ('male', 'female'):
            T = collections.Counter(); N = 0; dur = 0
            for k in L or PH.ALL:
                f = '/home/claude/data/wd1_%s/%s_%s.wav' % (t, sx, k)
                if not os.path.exists(f): continue
                sr, y = wavfile.read(f); y = y / 32768; dur += len(y) / sr; c = find(y, sr); al = PH.AL.align(resample_poly(y, 16000, sr), PH.ph_of(PH.ALL[k]))
                for tt, d, lv in c:
                    N += 1; j = min(range(len(al)), key=lambda j: 0 if al[j][1] <= tt < al[j][2] else min(abs(al[j][1] - tt), abs(al[j][2] - tt))); T['%s>%s' % (al[j - 1][0] if j else '#', al[j][0])] += 1
            print('%-10s %-6s %3d in %3.0f s = %.2f / s | %s' % (t, sx, N, dur, N / max(dur, 1), ' '.join('%s:%d' % q for q in T.most_common(14))), flush=True)
