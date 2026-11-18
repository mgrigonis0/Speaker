"""D18: the men's F2 locus equations (NUS, sung, the six atlas men): F2 at the vowel onset (+5 ms) against F2 at the
vowel's middle, per consonant group. python3 d18_locus.py"""
import os, sys, glob, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT
GROUPS = dict(dental=('dh', 'th'), alveolar_stop=('d', 't'), alveolar_nasal=('n',), alveolar_fric=('s', 'z'), lateral=('l',),
              labial=('b', 'p', 'm'), velar=('k', 'g'))
def measure():
    R = {g: [] for g in GROUPS}
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        seg = HB.labels(name); snd = None
        for i in range(len(seg) - 1):
            g = [k for k, v in GROUPS.items() if seg[i][2] in v]
            if not g or seg[i + 1][2] not in HB.VOWELS or seg[i + 1][1] - seg[i + 1][0] < 0.08: continue
            a, b, v = seg[i + 1]
            if snd is None: snd = parselmouth.Sound(os.path.join(HB.NUS_WAV, name + '.wav'))
            F = snd.extract_part(a - 0.05, b).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
            on = F.get_value_at_time(2, 0.055); mid = np.nanmedian([F.get_value_at_time(2, 0.05 + q * (b - a)) for q in (0.4, 0.5, 0.6)])
            if np.isfinite(on) and np.isfinite(mid): R[g[0]].append((mid, on))
    out = {}
    for g, L in R.items():
        X, Y = np.array(L).T; k, c = np.polyfit(X, Y, 1)
        out[g] = dict(n=len(L), slope=round(float(k), 3), intercept=round(float(c), 1), locus=round(float(c / (1 - k))), r=round(float(np.corrcoef(X, Y)[0, 1]), 2))
        print(g, out[g])
    return out
if __name__ == '__main__':
    o = measure(); d = os.path.join(HERE, '..', 'research', 'runs', 'd18'); os.makedirs(d, exist_ok=True)
    json.dump(o, open(os.path.join(d, 'locus_men.json'), 'w'), indent=1)
