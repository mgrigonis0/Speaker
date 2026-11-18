"""D24: stop releases, ours against the NUS men. a-C-a (atlas plans, the men's median hold, aa context) for p t k b d g:
the engine's own narrowest-constriction area after the release (trace column 0): its rate over the first 10 ms (Poort
1995: labial 35-50, alveolar 20-30 cm²/s); and the release's spectrum: band shares 0.5-1 / 1-2 / 2-4 / 4-8 kHz in the
24 ms from 4 ms before the hold's end, and its level re the following vowel. Men: the same window at the end of each
NUS-labelled stop before a vowel (6 atlas men, sung).
    [switches] python3 d24_burst.py TAG"""
import os, sys, glob, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import atlas as AT, score as SC, human_bench as HB, v2
B = ((500, 1000), (1000, 2000), (2000, 4000), (4000, 8000))
def shares(x, sr):
    x = x * np.hanning(len(x)); S = np.abs(np.fft.rfft(x, 4096)) ** 2; fr = np.fft.rfftfreq(4096, 1 / sr)
    e = np.array([S[(fr >= lo) & (fr < hi)].sum() for lo, hi in B]) + 1e-20; return 10 * np.log10(e / e.sum()), 10 * np.log10(np.mean(x ** 2) + 1e-20)
def men(c):
    R = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        seg = HB.labels(name); x = None
        for i in range(len(seg) - 1):
            a, b, p = seg[i]
            if p != c or seg[i + 1][2] not in HB.VOWELS or seg[i + 1][1] - seg[i + 1][0] < 0.1: continue
            if x is None: sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
            sh, lv = shares(x[int((b - 0.004) * sr):int((b + 0.020) * sr)], sr)
            c0, d0 = seg[i + 1][0], seg[i + 1][1]; _, lvv = shares(x[int((c0 + 0.4 * (d0 - c0)) * sr):int((c0 + 0.4 * (d0 - c0) + 0.024) * sr)], sr)
            R.append(np.r_[sh, lv - lvv])
    return np.array(R)
def ours(c):
    v2.TRACE = 1
    seg = AT.vcv('aa', c, AT.load_refs()[c]['dur']); off = HB.LEAD - seg[0][0]
    path, s = AT.render_seg(seg, 'd24_%s_%s' % (c, TAG)); tr = np.asarray(v2.LAST_TRACE)
    sr, x = HB.read_wav(path); b = s[1][1]
    am = tr[:, 0]; n_b = int(b * v2.FS); k = np.where(am[n_b - int(0.03 * v2.FS):n_b + int(0.06 * v2.FS)] > 2 * v2.FLOOR)[0]
    rate = np.nan
    if len(k):
        n0 = n_b - int(0.03 * v2.FS) + k[0]; w = am[n0:n0 + int(0.010 * v2.FS)]
        rate = np.polyfit(np.arange(len(w)) / v2.FS, w, 1)[0]
    sh, lv = shares(x[int((b - 0.004) * sr):int((b + 0.020) * sr)], sr)
    c0, d0 = s[2][0], s[2][1]; _, lvv = shares(x[int((c0 + 0.4 * (d0 - c0)) * sr):int((c0 + 0.4 * (d0 - c0) + 0.024) * sr)], sr)
    return rate, np.r_[sh, lv - lvv]
if __name__ == '__main__':
    TAG = sys.argv[1]; out = {}
    for c in ('p', 't', 'k', 'b', 'd', 'g'):
        M = men(c); m = np.median(M, 0); r, o = ours(c)
        err = float(np.mean(np.abs(o[:4] - m[:4])))
        out[c] = dict(rate=round(float(r), 1), ours=np.round(o, 1).tolist(), men=np.round(m, 1).tolist(), n_men=len(M), shape_err=round(err, 1))
        print('%s  rate %5.1f cm²/s | shares 0.5-1/1-2/2-4/4-8 kHz, level re vowel: ours %s  men(n %3d) %s | shape err %.1f dB' %
              (c, r, np.round(o, 1), len(M), np.round(m, 1), err), flush=True)
    d = os.path.join(HERE, '..', 'research', 'runs', 'd24'); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, 'burst_%s.json' % TAG), 'w'), indent=1)
