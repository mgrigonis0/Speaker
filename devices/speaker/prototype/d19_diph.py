"""D19 (2026-11-18): the sung diphthongs' formant paths (ow as in "boat", aw as in "down") and the dental onset's F1.
NUS men (sung) and GTSinger's tenor; F1 / F2 at 10 25 50 75 90 % of the vowel (Praat Burg, medians).
    python3 d19_diph.py"""
import os, sys, glob, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT, gts
Q = (0.1, 0.25, 0.5, 0.75, 0.9)
def path(snd, a, b):
    F = snd.extract_part(a - 0.02, b + 0.02).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    return [[F.get_value_at_time(k, 0.02 + q * (b - a)) for q in Q] for k in (1, 2)]
def nus(vowel, prev=None):
    R = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        seg = HB.labels(name); snd = None
        for i in range(1, len(seg)):
            a, b, p = seg[i]
            if p != vowel or b - a < 0.12 or (prev and seg[i - 1][2] not in prev): continue
            if snd is None: snd = parselmouth.Sound(os.path.join(HB.NUS_WAV, name + '.wav'))
            R.append(path(snd, a, b))
    return np.array(R)
def tenor(word, vph):
    R = []
    for x in gts.find([word])[word]:
        if x['singer'] != 'EN-Tenor-1': continue
        tg = gts.textgrid(x['wav'][:-4] + '.TextGrid'); ph = [r for r in tg['phone'] if r[0] >= x['a'] - 1e-4 and r[1] <= x['b'] + 1e-4]
        v = [r for r in ph if r[2].upper().startswith(vph)]
        if not v or v[0][1] - v[0][0] < 0.12: continue
        R.append(path(parselmouth.Sound(x['wav']), v[0][0], v[0][1]))
    return np.array(R)
if __name__ == '__main__':
    out = {}
    for tag, R in (('NUS men ow (all)', nus('ow')), ('NUS men ow after b/d/t/g/k/p', nus('ow', ('b', 'd', 't', 'g', 'k', 'p'))),
                   ('NUS men aw (all)', nus('aw')), ('NUS men aw after d/t/n', nus('aw', ('d', 't', 'n'))),
                   ('tenor "down" AW', tenor('down', 'AW')), ('tenor "know"/"go"/"so" OW', np.concatenate([r for r in (tenor('know', 'OW'), tenor('go', 'OW'), tenor('so', 'OW')) if len(r)]))):
        m = np.nanmedian(R, 0) if len(R) else None
        if m is None: print(tag, 'none'); continue
        out[tag] = dict(n=len(R), F1=np.round(m[0]).tolist(), F2=np.round(m[1]).tolist())
        print('%-32s n %3d  F1 %s  F2 %s' % (tag, len(R), np.round(m[0]).astype(int), np.round(m[1]).astype(int)), flush=True)
    d = os.path.join(HERE, '..', 'research', 'runs', 'd19'); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, 'diph_men.json'), 'w'), indent=1)
