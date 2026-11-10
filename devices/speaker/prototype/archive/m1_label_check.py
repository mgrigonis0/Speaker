"""Phase M1 check: are NUS-48E sung phone boundaries where the sound changes?
For each labelled /s/ /sh/ (strong frication) find the span where the 4-10 kHz band level is above halfway (dB) between its
level at the label centre and the minimum within the label +-60 ms (the run around the centre); compare its edges with the label edges. Same for voiceless stops: the closure is the span
where the 0.1-4 kHz level is below halfway between the centre and the
neighbouring vowels (needs a dip of 15 dB). Uses the one sung wav per singer in $NUS_WAV."""
import os, glob, json
import numpy as np
import scipy.signal as ss
import scipy.io.wavfile as wf

NUS = os.environ.get('NUS_DIR', '/home/claude/data/nus')
WAV = os.environ.get('NUS_WAV', '/home/claude/data/nus_wav')
HERE = os.path.dirname(os.path.abspath(__file__))


def band_db(x, sr, lo, hi, hop=0.002):
    b, a = ss.butter(4, [lo / (sr / 2), min(hi / (sr / 2), 0.99)], 'band')
    y = ss.filtfilt(b, a, x) ** 2
    n = int(hop * sr); w = int(0.01 * sr)
    e = np.convolve(y, np.ones(w) / w, 'same')[::n]
    return 10 * np.log10(e + 1e-12), hop


def run(mask, c):
    """contiguous True run containing index c (or the nearest True index)."""
    if not mask[c]:
        idx = np.where(mask)[0]
        if len(idx) == 0: return 0, len(mask) - 1
        c = idx[np.argmin(abs(idx - c))]
    a = c
    while a > 0 and mask[a - 1]: a -= 1
    b = c
    while b < len(mask) - 1 and mask[b + 1]: b += 1
    return a, b


def main():
    off = dict(fric_on=[], fric_off=[], stop_on=[], stop_off=[])
    for w in sorted(glob.glob(os.path.join(WAV, '*_sing_*.wav'))):
        base = os.path.basename(w)[:-4]
        lab = os.path.join(NUS, base + '.txt')
        if not os.path.exists(lab): continue
        sr, x = wf.read(w); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
        hf, hop = band_db(x, sr, 4000, 10000); lf, _ = band_db(x, sr, 100, 4000)
        L = [ln.split() for ln in open(lab) if len(ln.split()) >= 3]
        for i, (t0, t1, ph) in enumerate(L):
            t0, t1 = float(t0), float(t1); ph = ph.lower()
            i0, i1 = int((t0 - 0.06) / hop), int((t1 + 0.06) / hop)
            if i0 < 0 or i1 >= len(hf): continue
            if ph in ('s', 'sh'):
                seg = hf[i0:i1]; c = int((t0 + t1) / 2 / hop) - i0
                thr = 0.5 * (seg[c] + seg.min())
                if seg[c] - seg.min() < 10: continue
                a, b = run(seg > thr, c)
                if a == 0 or b == len(seg) - 1: continue
                off['fric_on'].append((i0 + a) * hop - t0); off['fric_off'].append((i0 + b) * hop - t1)
            if ph in ('p', 't', 'k') and 0 < i < len(L) - 1 and L[i - 1][2] not in ('sil', 'sp') and L[i + 1][2] not in ('sil', 'sp'):
                seg = lf[i0:i1]; c = int((t0 + t1) / 2 / hop) - i0
                ref = min(seg[:15].max(), seg[-15:].max())
                if ref - seg[c] < 15: continue
                a, b = run(seg < 0.5 * (ref + seg[c]), c)
                if a == 0 or b == len(seg) - 1: continue
                off['stop_on'].append((i0 + a) * hop - t0); off['stop_off'].append((i0 + b) * hop - t1)
    res = {}
    for k, v in off.items():
        v = np.array(v) * 1000
        res[k] = dict(n=len(v), med_ms=round(float(np.median(v)), 1), abs_p50_ms=round(float(np.median(abs(v))), 1),
                      abs_p90_ms=round(float(np.percentile(abs(v), 90)), 1))
        print('%-9s n=%4d  median offset %+6.1f ms  |offset| p50 %5.1f  p90 %5.1f ms' % (k, *res[k].values()))
    json.dump(res, open(os.path.join(HERE, '..', 'renders', 'm1_label_check.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
