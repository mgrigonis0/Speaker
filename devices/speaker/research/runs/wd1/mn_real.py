"""wd2: real singers' m and n hums (VocalSet, CC BY 4.0: Caro, Dona, Row): spectrum at the frames where the phoneme recogniser reads m or n, dB re 0-600 Hz.
mn_real.py f|m [ours TAG]   (ours: at the same kind of frames)"""
import sys, os, glob, io, contextlib, numpy as np
A = sys.argv[1:]; sys.argv = ['phones.py', '/nonexistent/*']
with contextlib.redirect_stdout(io.StringIO()): import phones as PH
import torch, soundfile as sf; from scipy.signal import resample_poly
torch.set_num_threads(4); B = [(0, 600), (600, 900), (900, 1200), (1200, 1500), (1500, 1900), (1900, 2400), (2400, 3000), (3000, 4000)]
F = sorted(glob.glob('/home/claude/data/vsmore/%s*.wav' % A[0]))[:24] if len(A) < 2 else sorted(glob.glob('/home/claude/data/wd1_%s/%s_*.wav' % (A[1], dict(f='female', m='male')[A[0]]))); R = {'m': [], 'n': []}
for q in F:
    y, sr = sf.read(q); y = y if y.ndim == 1 else y[:, 0]; y = y[:sr * 20]; x = resample_poly(y, 16000, sr)
    with torch.inference_mode(): L = torch.softmax(PH.M(torch.tensor((x - x.mean()) / x.std(), dtype=torch.float32)[None]).logits[0], -1).numpy()
    f = np.fft.rfftfreq(4096, 1 / 16000)
    for i in range(L.shape[0]):
        s = PH.V[int(L[i].argmax())]
        if s in R and L[i].max() > .6:
            c = i * 320 + 200; best = None
            for d in range(-960, 961, 160):                      # the hum = the frame near by with least energy above 600 Hz against below
                g = x[max(0, c + d - 240):c + d + 240]
                if len(g) < 480: continue
                P = np.abs(np.fft.rfft(g * np.hanning(480), 4096)) ** 2; e = np.array([10 * np.log10(P[(f >= a) & (f < b)].sum() + 1e-12) for a, b in B]); r = e - e[0]
                if e[0] > 10 * np.log10(np.mean(x ** 2) * 480 * 4096 / 8 + 1e-12) - 25 and (best is None or r[1:].max() < best[1:].max()): best = r
            if best is not None: R[s].append(best)
for s in R: print(A, s, len(R[s]), 'median', ' '.join('%4.0f' % v for v in np.median(R[s], 0)) if R[s] else '')
if R['m'] and R['n']: print('   m - n         ', ' '.join('%4.0f' % v for v in np.median(R['m'], 0) - np.median(R['n'], 0)))
