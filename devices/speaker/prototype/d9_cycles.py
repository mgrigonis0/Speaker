"""D9: pitch per glottal cycle (from v2's own glottal flow, no tracker) through a-C-a, the atlas plans, constant pitch
target (no ear). -> F0 in semitones re the second vowel's settled pitch, every cycle from 60 ms before to 200 ms after
the consonant's end.
    python3 d9_cycles.py s z f v t d m"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import atlas as AT, score as SC, human_bench as HB, v2


def render(seg):
    real = SC.timeline; SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg)
    try: art = SC.build([], v2.CPS)
    finally: SC.timeline = real
    cps = v2.CPS; nf = len(art['lens']); N = int(nf / cps * v2.FS)
    hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    y, ug, ag = v2.synth(np.array(art['aopen'], float), np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']),
                         np.full(nf, AT.F0), SC.breath(np.full(nf, AT.F0), cps, N), teeth=art['teeth'], holds=hv)
    return np.asarray(ug, float), art


def cycles(ug):
    """cycle starts = upward crossings of the flow's running mean (after a 1 ms smooth); -> (times, F0)"""
    from scipy.ndimage import uniform_filter1d
    m = uniform_filter1d(ug, int(v2.FS / 60)); x = ug - m
    up = np.where((x[:-1] < 0) & (x[1:] >= 0))[0]
    up = up[np.r_[True, np.diff(up) > v2.FS / 600]]
    t = up[1:] / v2.FS; f = v2.FS / np.diff(up)
    ok = (f > 70) & (f < 400)
    return t[ok], f[ok]


if __name__ == '__main__':
    for c in sys.argv[1:]:
        seg = AT.vcv('aa', c, AT.load_refs()[c]['dur']); off = HB.LEAD - seg[0][0]
        ug, art = render(seg)
        t, f = cycles(ug); b = seg[1][1] + off; a = seg[1][0] + off
        ref = np.median(f[(t > b + 0.15) & (t < b + 0.22)])
        sel = (t > a - 0.06) & (t < b + 0.2)
        st = 12 * np.log2(f[sel] / ref)
        print('%-3s hold %.0f ms | cycles (ms re release: st): %s' % (c, (b - a) * 1000,
              ' '.join('%+.0f:%+.1f' % ((tt - b) * 1000, s) for tt, s in zip(t[sel], st))))
