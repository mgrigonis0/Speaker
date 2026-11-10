"""S2a preview render: /a/ from the coupled fold + tract physics, no performance layer.
Lung pressure swell 3 -> 10 -> 3 cmH2O per note, pitch from fold tension q. Writes ../renders/s2a_preview.wav"""
import os, sys, pickle, numpy as np, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_glottis as G
FS = G.FS_INT
cache = pickle.load(open(os.path.join(HERE, 'out', 'shape_cache2.pkl'), 'rb'))
shapes = {(k[0], k[1]): v[0] for k, v in cache.items()}
arr, keys = G.build(shapes[((640, 1190, 2390), 43)], 43 * 0.397)
notes = [(0.76, 1.6), (0.85, 1.6), (0.68, 2.4)]          # q, seconds (F0 ~ 145 q Hz)
Pl, q, xr = [], [], []
for qq, d in notes:
    n = int(d * FS); t = np.arange(n) / n
    sw = 3.0 + 7.0 * np.sin(np.pi * t) ** 1.5
    Pl.append(sw * G.CMH2O); q.append(np.full(n, qq)); xr.append(np.full(n, 0.01))
Pl = np.concatenate(Pl); q = np.concatenate(q); xr = np.concatenate(xr)
k = int(0.03 * FS); q = np.convolve(np.pad(q, k, mode='edge'), np.ones(k) / k, 'same')[k:-k]
out, Ug, Ag, Ps, x1, x2 = G.run(arr, keys, len(Pl) / FS, Pl, q, xr, 0.0, rec_every=8)
y = G.to44(out); y = y / np.max(np.abs(y)) * 0.8
w = wave.open(os.path.join(HERE, '..', 'renders', 's2a_preview.wav'), 'wb')
w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
print('ok', len(y) / 44100)
