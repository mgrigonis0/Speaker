"""Compare two movement plans for the same line (2026-11-07): VocalTractLab's own (segments -> gestural score -> tract
sequence -> tube areas) and ours (`score.build` -> open areas). Per consonant: the narrowest area reached, how long the
tract stays below 0.05 cm^2 ("closed or nearly"), and the closing / opening times (constriction area from 10 % to 90 %
of its log-area excursion between the neighbouring vowel and the minimum). Also vowel-to-vowel area-function shape
(log-area correlation) is not compared here: the anatomies differ.
Usage: python3 compare_plans.py   (row line: tools/vtl/row_full.seg vs judge.ROW_TEXT / ROW_NOTES)
"""
import os, sys, ctypes as C, re, tempfile
import numpy as np
VTL = os.environ.get('VTL_DIR', '/home/claude/ref/vtl')
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'devices', 'speaker', 'prototype', 'archive')); sys.path.insert(0, os.path.join(REPO, 'devices', 'speaker', 'prototype'))

CONS = {'p', 'b', 't', 'd', 'k', 'g', 'm', 'n', 'N', 'f', 'v', 's', 'z', 'S', 'Z', 'T', 'D', 'l', 'r', 'R', 'j', 'w', 'h', 'C', 'x', 'pf', 'ts', 'tS', 'dZ'}


def stats(t, amin, a, b, prev_v, next_v):
    """t (s), amin(t) = narrowest cross-section per frame; [a, b] the consonant's interval"""
    seg = (t >= a) & (t <= b)
    if not seg.any(): return None
    m = amin[seg].min(); below = (amin < 0.05) & (t >= a - 0.1) & (t <= b + 0.1)
    def ttime(v0, side):
        la0, lam = np.log(max(v0, 1e-4)), np.log(max(m, 1e-4))
        if la0 - lam < 0.5: return np.nan
        lo, hi = lam + 0.1 * (la0 - lam), lam + 0.9 * (la0 - lam)
        i_m = np.nonzero(seg)[0][np.argmin(amin[seg])]
        la = np.log(np.maximum(amin, 1e-4))
        if side == 'in':
            j = i_m
            while j > 0 and la[j] < lo: j -= 1
            k = j
            while k > 0 and la[k] < hi: k -= 1
        else:
            j = i_m
            while j < len(la) - 1 and la[j] < lo: j += 1
            k = j
            while k < len(la) - 1 and la[k] < hi: k += 1
        return abs(t[j] - t[k])
    return dict(min=m, below_ms=below.sum() * (t[1] - t[0]) * 1e3, close_ms=ttime(prev_v, 'in') * 1e3,
                open_ms=ttime(next_v, 'out') * 1e3)


def vtl_plan(seg_file):
    L = C.CDLL(os.path.join(VTL, 'lib', 'libVocalTractLabApi.so'))
    assert L.vtlInitialize(os.path.join(VTL, 'resources', 'JD3.speaker').encode()) == 0
    d = tempfile.mkdtemp(); ges = os.path.join(d, 'x.ges'); tsq = os.path.join(d, 'x.txt')
    assert L.vtlSegmentSequenceToGesturalScore(seg_file.encode(), ges.encode(), False) == 0
    assert L.vtlGesturalScoreToTractSequence(ges.encode(), tsq.encode()) == 0
    lines = [ln for ln in open(tsq) if ln.strip() and not ln.startswith('#')]
    nfr = int(lines[3].split()[0]) if len(lines[3].split()) == 1 else None
    rows = [list(map(float, ln.split())) for ln in lines if len(ln.split()) > 5]
    sr = C.c_int(); nts = C.c_int(); nvt = C.c_int(); ngl = C.c_int(); a1 = C.c_int(); a2 = C.c_int()
    L.vtlGetConstants(C.byref(sr), C.byref(nts), C.byref(nvt), C.byref(ngl), C.byref(a1), C.byref(a2))
    nt, nv = nts.value, nvt.value
    tract = [r for r in rows if len(r) == nv]
    amin = []
    for tp in tract:
        ln = (C.c_double * nt)(); ar = (C.c_double * nt)(); at = (C.c_int * nt)()
        inc = C.c_double(); tts = C.c_double(); vel = C.c_double()
        L.vtlFastTractToTube((C.c_double * nv)(*tp), ln, ar, at, C.byref(inc), C.byref(tts), C.byref(vel))
        amin.append(min(ar[5:]))                    # above the larynx tube
    amin = np.array(amin); t = np.arange(len(amin)) * 110 / 44100.0   # tract sequence: one frame per 110 samples
    segs = []; t0 = 0.0
    for ln in open(seg_file):
        mm = re.search(r'name = ([^;]*); duration_s = ([0-9.]+)', ln)
        if mm: segs.append((mm.group(1).strip(), t0, t0 + float(mm.group(2)))); t0 += float(mm.group(2))
    return t, amin, segs


def ours():
    import singer as S, lyrics as LY, score as SC, judge
    art = SC.build(LY.parse(judge.ROW_TEXT, judge.ROW_NOTES), S.CPS * 10)
    ao = np.asarray(art['aopen']); amin = ao[:, 5:].min(axis=1); t = np.arange(len(amin)) / (S.CPS * 10)
    return t, amin, [(p, a, b) for k, ph, a, b, p in art['events']]


def report(name, t, amin, cons, vowel_level):
    print('== %s' % name)
    rows = []
    for ph, a, b in cons:
        r = stats(t, amin, a, b, vowel_level(a, -1), vowel_level(b, +1))
        if r: rows.append((ph, r)); print('  %-3s %.2f  min %.4f  <0.05 for %4.0f ms  close %4.0f ms  open %4.0f ms' % (ph, a, r['min'], r['below_ms'], r['close_ms'], r['open_ms']))
    for k in ('below_ms', 'close_ms', 'open_ms'):
        v = [r[k] for p, r in rows if np.isfinite(r[k])]
        print('  median %-9s %.0f ms (n %d)' % (k, np.median(v) if v else np.nan, len(v)))


if __name__ == '__main__':
    seg = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'row_full.seg')
    t, a, segs = vtl_plan(seg)
    vl = lambda x, s: float(np.median(a[(t > x + s * 0.12) & (t < x + s * 0.12 + 0.04)] if s > 0 else a[(t > x - 0.16) & (t < x - 0.12)])) if True else 0
    report('VocalTractLab plan (its own timing)', t, a, [(p, x, y) for p, x, y in segs if p in CONS], lambda x, s: vl(x, s))
    t, a, ev = ours()
    vo = lambda x, s: float(np.median(a[(t > x + 0.12) & (t < x + 0.16)] if s > 0 else a[(t > x - 0.16) & (t < x - 0.12)]))
    report('our plan', t, a, [(p.lower(), x, y if y > x else x + 1e-3) for p, x, y in ev], vo)
