"""wd2: more sounds of the same real singers for the comparison: their straight Caro and Dona and vibrato Row (VocalSet, CC BY 4.0), every second frame,
layers as near.py. Needed when our line holds sounds that Row does not. /opt/mm/env/bin/python near_more.py SEX   (audio unpacked by tools/setup_rows.py)"""
import os, sys, glob, re, numpy as np, near as NR, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
def build(sex, part=0, of=1):
    P = sorted(glob.glob(NR.D + 'vsmore/%s*.wav' % sex[0])); out = []
    for f in P[part::of]:
        c = f[:-4] + '.npy'
        if not os.path.exists(c):
            n = sf.info(f).duration; A = [NR.feat(f, (a, min(a + 15, n))) for a in np.arange(0, n - .5, 15)]; A = np.concatenate(A, 1); x, sr = sf.read(f); h = int(.02 * sr); e = np.array([(x[i * h:i * h + h] ** 2).mean() for i in range(len(x) // h)]); e = np.r_[e, np.zeros(A.shape[1])][:A.shape[1]]
            np.save(c, A[:, e > np.percentile(e, 90) * 1e-3][:, ::2].astype(np.float16)); print(os.path.basename(f), flush=True)
def more(sex): return np.concatenate([np.load(f).astype(np.float32) for f in sorted(glob.glob(NR.D + 'vsmore/%s*.npy' % sex[0]))], 1)
if __name__ == '__main__': build(sys.argv[1], *(int(v) for v in sys.argv[2:4]))
