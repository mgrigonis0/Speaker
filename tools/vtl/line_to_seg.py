"""Write a VocalTractLab segment file for a scorecard line from OUR score's timing (2026-11-07): consonant segments =
our consonant holds (zero-length glides / r: 60 ms), vowels fill the time between. Phones are mapped from ARPAbet to
the nearest of VTL's (German, JD3) phones — an approximation: English th / dh / w / r have no German equivalent
(th -> s, dh -> z, w -> U glide, r -> R uvular, as VTL's own inventory allows). Diphthongs map to VTL's aI aU OY.
So the render is VocalTractLab's OWN movement plan on our timing: what it shows is how understandable a working plan
makes the line, not how English it sounds.
Usage: python3 line_to_seg.py LINE  -> tools/vtl/<LINE>_own.seg, then vtl_render.py renders it."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'devices', 'speaker', 'prototype', 'archive')); sys.path.insert(0, os.path.join(REPO, 'devices', 'speaker', 'prototype'))
import lyrics as LY, score as SC, singer as S, scorecard as K   # noqa: E402

V = {'IY': 'i:', 'IH': 'I', 'EH': 'E', 'AE': 'E', 'AA': 'a:', 'AH': 'a', 'AO': 'O', 'UH': 'U', 'UW': 'u:', 'ER': '96',
     'AY': 'aI', 'AW': 'aU', 'OY': 'OY', 'OW': 'o:', 'EY': 'e:'}
CN = {'P': 'p', 'B': 'b', 'T': 't', 'D': 'd', 'K': 'k', 'G': 'g', 'F': 'f', 'V': 'v', 'S': 's', 'Z': 'z', 'SH': 'S',
      'ZH': 'Z', 'TH': 's', 'DH': 'z', 'HH': 'h', 'M': 'm', 'N': 'n', 'NG': 'N', 'L': 'l', 'R': 'R', 'Y': 'j', 'W': 'U',
      'CH': 'tS', 'JH': 'dZ'}


def main():
    name = sys.argv[1]
    text, notes = K.LINES[name]
    sy = LY.parse(text, notes); art = SC.build(sy, S.CPS)
    vow = [v[0].rstrip('012') for _, _, _, v, _ in sy]
    ev = sorted([(a, max(b, a + 0.06), p) for k, ph, a, b, p in art['events']])
    T = sum(d for m, d in art['notes'])
    # note boundaries: vowel k sounds inside note k
    tb = [0.0]
    for m, d in art['notes']: tb.append(tb[-1] + d)
    segs = [('', ev[0][0] if ev and ev[0][0] > 0.01 else 0.05)]
    t = segs[0][1]
    for a, b, p in ev + [(T, T, None)]:
        if a > t + 0.01:                                   # a vowel fills the gap: the note sounding at its middle
            mid = 0.5 * (a + t); k = max(0, min(len(vow) - 1, sum(1 for x in tb[1:] if x <= mid)))
            if p is None and sy[-1][4]:                    # after the line's final coda: silence, not a vowel
                segs.append(('', a - t))
            else:
                segs.append((V.get(vow[k], '@'), a - t))
            t = a
        if p is None: break
        seg = CN.get(p.rstrip('012'), p.lower())
        if seg == 'tS': segs += [('t', 0.5 * (b - max(a, t))), ('S', 0.5 * (b - max(a, t)))]
        elif seg == 'dZ': segs += [('d', 0.5 * (b - max(a, t))), ('Z', 0.5 * (b - max(a, t)))]
        else: segs.append((seg, b - max(a, t)))
        t = b
    segs.append(('', 0.15))
    out = os.path.join(HERE, '%s_own.seg' % name)
    with open(out, 'w') as f:
        for n_, d in segs:
            if d > 0.005: f.write('name = %s; duration_s = %.3f;\n' % (n_, d))
    print(out, ' '.join(n_ for n_, d in segs if d > 0.005))


if __name__ == '__main__':
    main()
