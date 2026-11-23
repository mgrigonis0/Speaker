"""d40: our sung vowel formants measured as d40_vtargets measures the NUS men's, on renders/asr/TAG/*.wav (spans from the
plan with today's settings): monophthong keys at 30-70 %, diphthong start keys at 30 % and 85 % of the whole vowel.
python3 d40_vours.py TAG  -> research/runs/d40/vours_TAG.json (keyed by the NUS phone) + a table vs vtargets_men.json"""
import os, sys, glob, json, numpy as np, parselmouth
os.environ.setdefault('SUITE_SET', '3')
import cfg, lyrics as LY, score as SC, asr_suite as S
from scipy.io import wavfile
MAP = {'aa': 'aa', 'ae': 'ae', 'ah': 'ah', 'eh': 'eh', 'er': 'er', 'ih': 'ih', 'ii': 'iy', 'uh': 'uh', 'uu': 'uw', 'oo': 'ao'}
DMAP = {'ow0n': 'ow', 'ow0': 'ow', 'ey0n': 'ey', 'ey': 'ey', 'ay0': 'ay', 'aa_ay': 'ay', 'aw0p': 'aw', 'aw0': 'aw', 'oy0': 'oy'}
def measure(tag):
    R = {}; where = {}
    for f in sorted(glob.glob('../renders/asr/%s/*.wav' % tag)):
        k = os.path.basename(f)[:-4]
        if k not in S.SUITE: continue
        sr, x = wavfile.read(f); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
        fm = parselmouth.Sound(x / np.abs(x).max(), sr).to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5000)
        T_, N_ = S.SUITE[k]; notes, vt, ev, Tend = SC.timeline(LY.parse(T_, N_))
        last = -1
        for j, (tv, v) in enumerate(vt):
            if tv < last: continue
            b = min([e[2] for e in ev if e[2] > tv + 0.02] + [Tend]); last = b
            if b - tv < 0.15: continue
            def at(c, w):
                ts = np.linspace(tv + (c - w) * (b - tv), tv + (c + w) * (b - tv), 5)
                return [float(np.nanmedian([fm.get_value_at_time(i, t) for t in ts])) for i in (1, 2, 3)]
            nxt = vt[j + 1][1] if j + 1 < len(vt) else ''
            if v in DMAP and (j + 1 < len(vt) and vt[j + 1][0] < b):
                R.setdefault(DMAP[v] + '@30', []).append(at(0.30, 0.05)); R.setdefault(DMAP[v] + '@85', []).append(at(0.85, 0.05))
                where[DMAP[v]] = (v, nxt)
            elif v in MAP:
                R.setdefault(MAP[v], []).append(at(0.5, 0.2)); where[MAP[v]] = v
    return {k: dict(n=len(q), F=np.round(np.nanmedian(np.array(q), 0)).tolist()) for k, q in R.items()}, where
if __name__ == '__main__':
    tag = sys.argv[1]; O, W = measure(tag); json.dump(dict(F=O, keys=W), open('../research/runs/d40/vours_%s.json' % tag, 'w'), indent=1)
    M = json.load(open('../research/runs/d40/vtargets_men.json'))
    print('%-7s %-5s %-20s %-20s %s' % ('', 'n', 'men', 'ours', 'ours / men'))
    for k in sorted(O):
        if k in M: print('%-7s %-5d %-20s %-20s %s' % (k, O[k]['n'], M[k]['F'], O[k]['F'], ' '.join('%.2f' % (a / b) for a, b in zip(O[k]['F'], M[k]['F']))))
    print('our keys:', W)
