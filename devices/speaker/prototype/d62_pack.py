"""d62: listening pack. For a spread of the 289 phrases: our render (today's default, renders/lines/TAG), a beep, then the
GTSinger tenor singing the same words and notes (cut from his recording by the json's word times).
    python3 d62_pack.py [TAG] [N]   -> renders/listen_d62/<i>_<words>.mp3 and all.mp3 (N phrases, default 12)"""
import os, sys, json, re, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.io import wavfile
from scipy.signal import resample_poly
import d54_lines as DL
TAG = sys.argv[1] if len(sys.argv) > 1 else 'L62'; N = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SRC = os.path.join(HERE, '..', 'renders', 'lines', TAG); OUT = os.path.join(HERE, '..', 'renders', 'listen_d62'); os.makedirs(OUT, exist_ok=True)
SR = 44100
L = json.load(open(DL.FN))


def mono(x, sr):
    x = np.asarray(x, float); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: x = resample_poly(x, SR, sr)
    return x / (np.abs(x).max() + 1e-9) * 0.8


def singer(r):
    W = json.load(open(r['src'])); want = r['text'].lower().split()
    words = [(re.sub(r"[^a-z']", '', w['word'].lower()), w['start_time'], w['end_time']) for w in W]
    for i in range(len(words)):
        seq = [w for w in words[i:] if w[0] not in ('', 'sp', 'ap')][:len(want)]
        if [w[0] for w in seq] == [re.sub(r"[^a-z']", '', w) for w in want]:
            sr, x = wavfile.read(r['src'][:-5] + '.wav'); x = x.astype(float)
            return mono(x[max(0, int((seq[0][1] - 0.05) * sr)):int((seq[-1][2] + 0.15) * sr)], sr)
    return None


beep = 0.2 * np.sin(2 * np.pi * 1000 * np.arange(int(0.08 * SR)) / SR); gap = lambda s: np.zeros(int(s * SR))
idx = [int(i) for i in np.linspace(0, len(L) - 1, N)]
allp = []
for i in idx:
    fn = os.path.join(SRC, '%03d.wav' % i)
    if not os.path.exists(fn): continue
    sr, y = wavfile.read(fn); o = mono(y.astype(float), sr); s = singer(L[i])
    parts = [o, gap(0.5)] + ([beep, gap(0.35), s] if s is not None else [])
    w = np.concatenate(parts); name = '%03d_%s' % (i, '_'.join(L[i]['text'].split()[:4]))
    out = os.path.join(OUT, name + '.wav'); wavfile.write(out, SR, (w * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-b:a', '192k', out[:-4] + '.mp3'], check=True); os.remove(out)
    allp += [w, gap(1.2)]; print(name, 'singer' if s is not None else 'no singer match', flush=True)
out = os.path.join(OUT, 'all.wav'); wavfile.write(out, SR, (np.concatenate(allp) * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-b:a', '192k', out[:-4] + '.mp3'], check=True); os.remove(out)
