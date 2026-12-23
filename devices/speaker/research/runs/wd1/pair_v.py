"""wd2: blind pair, her v and th: new mouth shapes with v / dh fully voiced (as today's rule) against slightly open folds (SPEAKER_VFRIC_SET=V,DH,Z,ZH). Lines d12 d15 e23 e30. Key: blind_key_v.json"""
import os, json, random, numpy as np
from scipy.io import wavfile
H = os.path.dirname(os.path.abspath(__file__)); O = '/mnt/project-files/her_v_th_pair/'; os.makedirs(O, exist_ok=True); KF = H + '/blind_key_v.json'; assert not os.path.exists(KF)
def loud(y, sr): m = int(.02 * sr); e = (y[:len(y) // m * m].reshape(-1, m) ** 2).mean(1); return np.sqrt(np.sort(e)[len(e) // 2:].mean())
L = ['1', '2']; random.SystemRandom().shuffle(L); K = {}
for i, l in enumerate(L):
    out = []
    for k in ('d12', 'd15', 'e23', 'e30'): sr, y = wavfile.read('/home/claude/data/wd1_vp_%d/female_%s.wav' % (i, k)); y = y / 32768.; out += [y * .09 / loud(y, sr), np.zeros(int(.6 * sr))]
    y = np.concatenate(out); print(len(y) / sr, np.abs(y).max()); wavfile.write(O + 'v_th_%s.wav' % l, sr, (np.clip(y, -1, 1) * 32767).astype(np.int16)); K[l] = ['voiced only', 'slightly open'][i]
json.dump(K, open(KF, 'w'), sort_keys=True)
