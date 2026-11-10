"""K0.1 / M16 - consonant edges: how steep, and how spiky, every consonant boundary is (measurement only).

Formalises the ad-hoc edge measure of Routine 2 (2026-11-04b) so the same code runs on the singers, on VocalTractLab and
on our renders.

Measures (conventions, not model numbers):
  * steep: 0.3-8 kHz band level (10 ms Hann windows, 1 ms hop, dB); the largest |level change over 5 ms| within +-25 ms
    of the boundary (hand labels sit ~20 ms off), dB per 5 ms; sign kept (+ rise, - fall).
  * spike: 2-8 kHz level in 1 ms Hann windows (0.5 ms hop); peak within +-25 ms minus the median of the same +-25 ms, dB.
    A short broadband transient (a click) shows as a large spike; noise that follows a release keeps it small.
Boundaries: each consonant token's start ('in') and end ('out').
Real reference: NUS-48E men, sung, hand labels (clock fix M4.label_scale + residual shift M4.alignment; files with shift
> 30 ms excluded). Ours: renders/harness_<tag>.json events (zero-length point events skipped). VocalTractLab:
tools/vtl/row_full.seg (segment times).
Usage (prototype/): python3 m16_edges.py real            -> ../renders/m16_edges_real.json
                    python3 m16_edges.py ours <tag>      (needs renders/judge_harness_<tag>.wav + harness_<tag>.json)
                    python3 m16_edges.py vtl <wav>
"""
import os, sys, glob, json
import numpy as np
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import m4_consonant_reference as M4
from m1_nus_durations import MALE

REN = os.path.join(HERE, '..', 'renders')
PH = set(M4.PHONES)
SAMPA = {'b': 'b', 't': 't', 'd': 'd', 'dZ': 'jh', 'n': 'n', 'l': 'l', 'D': 'dh', 's': 's', 'r': 'r', 'j': 'y', 'm': 'm',
         'k': 'k', 'p': 'p', 'g': 'g', 'z': 'z', 'S': 'sh', 'Z': 'zh', 'f': 'f', 'v': 'v', 'T': 'th', 'h': 'hh', 'w': 'w', 'N': 'ng'}
W = 0.025


def tracks(x, sr):
    lvl = []
    for (lo, hi), win, hop in (((300, 8000), 0.010, 0.001), ((2000, 8000), 0.001, 0.0005)):
        y = sosfiltfilt(butter(4, [lo, min(hi, 0.45 * sr)], btype='bandpass', fs=sr, output='sos'), x)
        n = max(4, int(win * sr)); h = max(1, int(hop * sr)); w = np.hanning(n); w /= w.sum()
        e = np.convolve(y * y, w, 'same')[::h]
        lvl.append((10 * np.log10(e + 1e-14), hop))
    return lvl


def at(lv, t):
    (L, hop), (S, hs) = lv
    i0, i1 = int((t - W) / hop), int((t + W) / hop)
    if i0 < 5 or i1 + 5 >= len(L):
        return None
    d = L[i0 + 5:i1 + 1] - L[i0:i1 - 4]          # change over 5 ms
    k = int(np.argmax(np.abs(d)))
    j0, j1 = int((t - W) / hs), int((t + W) / hs)
    seg = S[j0:j1]
    return dict(steep=round(float(d[k]), 2), spike=round(float(seg.max() - np.median(seg)), 2))


def measure(x, sr, toks):
    """toks: [(phone, t0, t1)] -> rows."""
    lv = tracks(x, sr); out = []
    for ph, a, b in toks:
        for side, t in (('in', a), ('out', b)):
            r = at(lv, t)
            if r:
                out.append(dict(ph=ph, side=side, t=round(t, 3), **r))
    return out


def real():
    rows = []
    for w in sorted(glob.glob(os.path.join(M4.WAV, '*_sing_*.wav'))):
        base = os.path.basename(w)[:-4]
        if base.split('_')[0] not in MALE:
            continue
        lbl = os.path.join(M4.NUS, base + '.txt')
        if not os.path.exists(lbl):
            continue
        sr, x = M4.read_wav(w); k = M4.label_scale(sr)
        seq = [(a * k, b * k, p) for a, b, p in M4.load_labels(lbl)]
        P = M4.frames_power(x, sr); Ldb = 10 * np.log10(P.sum(1) + 1e-20)
        sh, c = M4.alignment(Ldb, seq)
        if abs(sh) > 0.030:
            continue
        toks = [(p, a + sh, b + sh) for a, b, p in seq if p in PH]
        rows += measure(x, sr, toks)
        print(base, len(toks), flush=True)
    st = {}
    for ph in sorted(PH):
        for side in ('in', 'out'):
            v = [r for r in rows if r['ph'] == ph and r['side'] == side]
            if len(v) < 5:
                continue
            s = np.array([abs(r['steep']) for r in v]); p = np.array([r['spike'] for r in v])
            st['%s|%s' % (ph, side)] = dict(n=len(v), steep=[round(float(q), 2) for q in np.percentile(s, [10, 50, 90])],
                                            spike=[round(float(q), 2) for q in np.percentile(p, [10, 50, 90])])
    json.dump(dict(conventions=__doc__.split('Measures')[1].split('Usage')[0].strip(), stats=st),
              open(os.path.join(REN, 'm16_edges_real.json'), 'w'), indent=1)
    return st


def compare(rows, st, label):
    nout = 0; res = []
    for r in rows:
        k = '%s|%s' % (r['ph'], r['side']); ref = st.get(k)
        if not ref:
            continue
        so = abs(r['steep']) > ref['steep'][2]; po = r['spike'] > ref['spike'][2]
        nout += so or po
        res.append(dict(r, steep_p90=ref['steep'][2], spike_p90=ref['spike'][2], over=('S' if so else '') + ('P' if po else '')))
    print('%s: %d / %d boundaries above the singers\' p90 (S steep, P spike)' % (label, nout, len(res)))
    for r in res:
        print('  %-3s %-3s %6.2f s  steep %6.1f (p90 %4.1f)  spike %5.1f (p90 %4.1f) %s' % (
            r['ph'], r['side'], r['t'], r['steep'], r['steep_p90'], r['spike'], r['spike_p90'], r['over']))
    return dict(n_over=nout, n=len(res), rows=res)


def vtl_toks(seg):
    toks, t = [], 0.0
    for ln in open(seg):
        nm = ln.split('name =')[1].split(';')[0].strip() if 'name =' in ln else None
        d = float(ln.split('duration_s =')[1].split(';')[0])
        if nm in SAMPA:
            toks.append((SAMPA[nm], t, t + d))
        t += d
    return toks


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'real':
        st = real(); print(json.dumps(st, indent=0)[:3000]); sys.exit(0)
    st = json.load(open(os.path.join(REN, 'm16_edges_real.json')))['stats']
    if mode == 'ours':
        tag = sys.argv[2]; ev = json.load(open(os.path.join(REN, 'harness_%s.json' % tag)))['events']
        toks = [(ph if ph in PH else p.lower(), a, b) for k, ph, a, b, p in ev if b > a]
        sr, x = M4.read_wav(os.path.join(REN, 'judge_harness_%s.wav' % tag))
        out = compare(measure(x, sr, toks), st, 'ours ' + tag)
        json.dump(out, open(os.path.join(REN, 'm16_edges_%s.json' % tag), 'w'), indent=1)
    elif mode == 'vtl':
        seg = os.path.join(HERE, '..', '..', '..', 'tools', 'vtl', 'row_full.seg')
        sr, x = M4.read_wav(sys.argv[2])
        out = compare(measure(x, sr, vtl_toks(seg)), st, 'VocalTractLab')
        json.dump(out, open(os.path.join(REN, 'm16_edges_vtl.json'), 'w'), indent=1)
