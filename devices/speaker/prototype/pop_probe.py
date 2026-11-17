"""C3a (2026-11-17): the stops' release "pop" (user: "consonant pops ... that chimera has"). Measurement only.

For each stop token: the release = the largest 2 ms rise of broadband level in the stop's last 60 % (+10 ms into the next
phone). Measured re the following vowel's mean level (100 Hz-8 kHz):
  peak    the loudest 2 ms frame within 10 ms after the release (dB re the vowel)
  thump   the same below 1 kHz (the pressure release; CHIMERA's "pop" is low-frequency)
  rise    dB gained over the 4 ms before the release frame (how sudden)
Men: every NUS sung token of the six atlas men in V-stop-V; ours / CHIMERA: the atlas a-C-a renders.
    python3 pop_probe.py [ours_tag]
"""
import os, sys, glob, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB
from scipy.signal import butter, sosfiltfilt
STOPS = ('p', 't', 'k', 'b', 'd', 'g')
FR = 0.002


def lev(x, sr, lo=100, hi=8000):
    y = sosfiltfilt(butter(4, [lo, min(hi, sr / 2 - 100)], 'band', fs=sr, output='sos'), x)
    n = int(FR * sr); m = len(y) // n
    return 10 * np.log10(np.mean(y[:m * n].reshape(m, n) ** 2, 1) + 1e-14)


def measure(x, sr, a, b, va, vb):
    """release = the largest 4 ms rise of the 1-8 kHz level inside the stop's last 60 %; peak / thump over the 6 ms after
    it, cut at the stop's end (so the next vowel's voicing onset is never taken for the burst)"""
    L = lev(x, sr); H = lev(x, sr, 1000, 8000); T = lev(x, sr, 50, 1000)
    i0 = int((a + 0.4 * (b - a)) / FR); i1 = int(b / FR)
    if i1 - i0 < 4: return None
    d = H[i0 + 2:i1] - H[i0:i1 - 2]
    r = i0 + 2 + int(np.argmax(d)); e = min(r + 3, i1)
    if e <= r: return None
    vref = np.mean(L[int(va / FR):int(vb / FR)]); vreft = np.mean(T[int(va / FR):int(vb / FR)])
    return dict(peak=float(L[r:e].max() - vref), thump=float(T[r:e].max() - vreft), rise=float(H[r] - H[r - 2]))


def men():
    import atlas as AT
    R = {p: [] for p in STOPS}
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        w = os.path.join(HB.NUS_WAV, name + '.wav')
        if not os.path.exists(w): continue
        seg = [s for s in HB.labels(name) if s[2] not in ('sil', 'sp')]
        sr, x = HB.read_wav(w)
        for i in range(1, len(seg) - 1):
            a, b, p = seg[i]
            if p in R and seg[i - 1][2] in HB.VOWELS and seg[i + 1][2] in HB.VOWELS and abs(seg[i - 1][1] - a) < 0.01 and abs(seg[i + 1][0] - b) < 0.01:
                m = measure(x, sr, a, b, seg[i + 1][0], seg[i + 1][1])
                if m: R[p].append(m)
    return R


def renders(kind, tag=''):
    import atlas as AT
    refs = AT.load_refs(); R = {p: [] for p in STOPS}
    for p in STOPS:
        for v in AT.CTX:
            if kind == 'chimera':
                f = os.path.join(HB.REN, 'cx', 'cx_%s_%s_%s.wav' % (v, p, v))
                S = json.load(open(f[:-4] + '.seg.json'))['segments']; s = [(a, b, q) for a, b, q, k in S]
            else:
                f = os.path.join(AT.OUT, '%s_%s_%s%s.wav' % (v, p, v, '_' + tag if tag else ''))
                seg = AT.vcv(v, p, refs[p]['dur']); off = HB.LEAD - seg[0][0]; s = [(a + off, b + off, q) for a, b, q in seg]
            if not os.path.exists(f): continue
            sr, x = HB.read_wav(f)
            m = measure(x, sr, s[1][0], s[1][1], s[2][0], s[2][1])
            if m: R[p].append(m)
    return R


def table(tag):
    M = men(); O = renders('ours', tag); C = renders('chimera')
    out = {}
    print('%-3s %-26s %-26s %-26s' % ('', 'men (n) peak/thump/rise', 'ours', 'CHIMERA'))
    for p in STOPS:
        row = []
        for R in (M, O, C):
            v = R[p]
            row.append('%3d  %+5.1f %+5.1f %4.1f' % (len(v), *[np.median([m[k] for m in v]) for k in ('peak', 'thump', 'rise')]) if v else '-')
        out[p] = row
        print('%-3s %-26s %-26s %-26s' % (p, *row))
    return out


if __name__ == '__main__':
    t = table(sys.argv[1] if len(sys.argv) > 1 else 'c2')
