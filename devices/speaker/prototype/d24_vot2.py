"""D24: VOT and aspiration level for p t k before a vowel: NUS men (sung, all tokens) vs ours (atlas a-C-a / i-C-i / u-C-u,
the men's median hold). Same detectors as d24_vot. python3 d24_vot2.py TAG"""
import os, sys, glob, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT, d24_vot as DV
tag = sys.argv[1]; out = {}
for c in ('p', 't', 'k'):
    M = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        seg = HB.labels(name); x = None
        for i in range(1, len(seg) - 1):
            a, b, p = seg[i]
            if p == c and seg[i + 1][2] in HB.VOWELS and seg[i - 1][2] in HB.VOWELS and len(M) < 60:
                if x is None: sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
                M.append(DV.vot(x, sr, a, b, seg[i + 1][1]))
    O = []
    for v in AT.CTX:
        seg = AT.vcv(v, c, AT.load_refs()[c]['dur']); path, s = AT.render_seg(seg, 'd24v_%s_%s_%s' % (v, c, tag))
        sr, x = HB.read_wav(path); O.append(DV.vot(x, sr, s[1][0], s[1][1], s[2][1]))
    M = np.array(M, float); O = np.array(O, float)
    out[c] = dict(men_vot=round(float(np.nanmedian(M[:, 0]))), men_asp=round(float(np.nanmedian(M[:, 1])), 1), n=len(M),
                  ours_vot=np.round(O[:, 0]).tolist(), ours_asp=np.round(O[:, 1], 1).tolist())
    print(c, out[c], flush=True)
json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd24', 'vot_%s.json' % tag), 'w'), indent=1)
