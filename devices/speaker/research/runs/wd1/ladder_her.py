"""wd2: her blind ladder (new mouth shapes + stack 2 against today): today / 1/3 / 2/3 / full, four lines no search saw (c5 c7 n3 c1), one file per step,
random letters, key in blind_key_her.json. Renders: wd1_wl_0 .. wl_3 (pack.py with PACK_ADD=base2.txt, K 0 / .333 / .667 / 1)."""
import os, json, random, numpy as np
from scipy.io import wavfile
import importlib.util, types
from scipy.signal import butter, sosfilt
D = '/home/claude/data/wd1_wl_'; O = '/mnt/project-files/her_voice_ladder/'; os.makedirs(O, exist_ok=True); KEYF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blind_key_her.json'); assert not os.path.exists(KEYF), 'already shuffled'
def loud(y, sr): m = int(.02 * sr); e = (y[:len(y) // m * m].reshape(-1, m) ** 2).mean(1); return np.sqrt(np.sort(e)[len(e) // 2:].mean())
def clicks(y, sr):
    h = sosfilt(butter(4, [4000, 12000], 'band', fs=sr, output='sos'), y); n = int(.002 * sr); e = 10 * np.log10((h[:len(h) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-9)
    m = np.array([np.median(e[max(0, i - 10):i + 11]) for i in range(len(e))]); return int(((e - m > 15) & (e > -65)).sum())
L = list('ABCD'); random.SystemRandom().shuffle(L); K = {}
for i, l in enumerate(L):
    out = []; c = 0
    for k in ('c5', 'c7', 'n3', 'c1'): sr, y = wavfile.read(D + '%d/female_%s.wav' % (i, k)); y = y / 32768.; y *= .09 / loud(y, sr); c += clicks(y, sr); out += [y, np.zeros(int(.6 * sr))]
    y = np.concatenate(out); print('step', i, 'clicks', c, 'peak %.2f' % np.abs(y).max(), '%.0f s' % (len(y) / sr)); wavfile.write(O + 'her_%s.wav' % l, sr, (np.clip(y, -1, 1) * 32767).astype(np.int16)); K[l] = ['today', '1/3', '2/3', 'full'][i]
json.dump(dict(sorted(K.items())), open(KEYF, 'w'), indent=1)
