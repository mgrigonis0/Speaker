"""wd1: the blind ladder for all kept fixes together (stack 2): today / 1/3 / 2/3 / full, one file per step (the man's three lines, then the woman's),
random letters, key in blind_key_words.json. Also prints click counts (4-12 kHz spikes) per step."""
import os, json, random
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
D = '/home/claude/data/wd1_'; S = {'today': 'chk_today', '1/3': 'g1', '2/3': 'g2', 'full': 'chk_k2'}; O = '/mnt/project-files/clearer_words_ladder/'; os.makedirs(O, exist_ok=True)
def loud(y, sr): m = int(.02 * sr); e = (y[:len(y) // m * m].reshape(-1, m) ** 2).mean(1); return np.sqrt(np.sort(e)[len(e) // 2:].mean())
def clicks(y, sr):
    h = sosfilt(butter(4, [4000, 12000], 'band', fs=sr, output='sos'), y); n = int(.002 * sr); e = 10 * np.log10((h[:len(h) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-9)
    m = np.array([np.median(e[max(0, i - 10):i + 11]) for i in range(len(e))]); return int(((e - m > 15) & (e > -65)).sum())
L = list('ABCD'); random.SystemRandom().shuffle(L); K = {}
for (n, d), l in zip(S.items(), L):
    out = []; c = {}
    for sx in ('male', 'female'):
        for k in ('c5', 'c3', 'c9'):
            sr, y = wavfile.read(D + d + '/%s_%s.wav' % (sx, k)); y = y / 32768.; y *= .09 / loud(y, sr); c[sx] = c.get(sx, 0) + clicks(y, sr); out += [y, np.zeros(int(.5 * sr))]
        out.append(np.zeros(int(.5 * sr)))
    y = np.concatenate(out); print(n, 'clicks', c, 'peak %.2f' % np.abs(y).max(), '%.0f s' % (len(y) / sr)); wavfile.write(O + 'words_%s.wav' % l, sr, (np.clip(y, -1, 1) * 32767).astype(np.int16)); K[l] = n
json.dump(dict(sorted(K.items())), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blind_key_words.json'), 'w'), indent=1)
