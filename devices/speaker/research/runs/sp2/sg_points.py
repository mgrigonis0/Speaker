"""sp2 step 1: the speech points that carry over to singing, measured the same way on the real singers (VocalSet Row,
straight takes, d105 alignment) and on ours (the Row bench, d108; default = D108_TAG _d114, today's defaults).
WORLD at 24 kHz, 5 ms; per vowel, its middle half:
  mv_in   the envelope's movement per 5 ms (mean |change| of the coded envelope's terms 1-59), as sp1 point 10
  wob     the f0's wobble around its own 50 ms smooth (cents, sd), as sp1 point 5 (vibrato, 5-6 Hz, mostly passes the
          smooth, so this is the fast part on top of it)
  ap      vowel aperiodicity, the lowest coded band (dB), as sp1 point 8
  flen    the line's last vowel / the median of its other vowels of the same note length class (the song's own timing:
          "stream", "dream" vs the rest)
    python3 -I sg_points.py [TAG ...]   -> points per sex: real median [q1 q3], ours"""
import os, sys, json, glob
import numpy as np
import soundfile as sf, pyworld as pw
from scipy.signal import resample_poly
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split()); FS = 24000


def measure(wav, ph):
    y, sr = sf.read(wav)
    if y.ndim > 1: y = y.mean(1)
    if sr != FS: y = resample_poly(y, FS, sr)
    y = y.astype(np.float64)
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=1000, frame_period=5.0)
    sp = pw.cheaptrick(y, f0, t, FS); ap = pw.d4c(y, f0, t, FS)
    mg = pw.code_spectral_envelope(sp, FS, 60); ba = pw.code_aperiodicity(ap, FS)
    mv, wb, aa, dv = [], [], [], []
    for p in ph:
        if p[0] not in VOW: continue
        a, b = int(p[2] / 0.005), int(p[3] / 0.005); L = b - a
        if L < 16: continue
        m0, m1 = a + L // 4, b - L // 4
        mv.append(float(np.abs(np.diff(mg[m0:m1, 1:60], axis=0)).mean()))
        aa.append(float(np.median(ba[m0:m1, 0])))
        ff = f0[m0:m1]
        if (ff > 0).all() and len(ff) >= 16:
            c = 1200 * np.log2(ff); sm = np.convolve(c, np.ones(10) / 10, 'same'); wb.append(float(np.std((c - sm)[5:-5])))
        dv.append((p[3] - p[2], p))
    return dict(mv_in=np.median(mv), wob=np.median(wb) if wb else np.nan, ap=np.median(aa))


_REAL = {}


def run(tag):
    R = {'male': [], 'female': []}; O = {'male': [], 'female': []}
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'real_points.json')
    if os.path.exists(cache): _REAL.update(json.load(open(cache)))
    for f in sorted(glob.glob('/home/claude/data/d105/vs_*_straight.json')):
        d = json.load(open(f))
        if not d['phrases']: continue
        s = d['take']['singer']; sex = 'female' if s.startswith('female') else 'male'
        if s not in _REAL: _REAL[s] = measure(d['take']['f'], [q for ph in d['phrases'] for q in ph['ph']])
        R[sex].append(_REAL[s])
        fo = '/home/claude/data/d108%s/ours_%s.json' % (tag, s)
        if os.path.exists(fo):
            o = json.load(open(fo))
            if o['phrases']: O[sex].append(measure(o['take']['f'], [q for ph in o['phrases'] for q in ph['ph']]))
    json.dump(_REAL, open(cache, 'w'), default=float)
    out = []
    for sex in ('male', 'female'):
        if not O[sex]: continue
        for k in ('mv_in', 'wob', 'ap'):
            r = np.array([x[k] for x in R[sex]]); o = np.array([x[k] for x in O[sex]])
            out.append('%-6s %-6s real %7.3f [%7.3f %7.3f]   ours%s %7.3f [%7.3f %7.3f]' % (sex, k, np.nanmedian(r), np.nanpercentile(r, 25), np.nanpercentile(r, 75), tag or '', np.nanmedian(o), np.nanpercentile(o, 25), np.nanpercentile(o, 75)))
    return out, R, O


if __name__ == '__main__':
    for tag in (sys.argv[1:] or ['_d114']):
        out, R, O = run(tag); print('\n'.join(out), flush=True)
        json.dump(dict(real=R, ours=O), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'points%s.json' % tag), 'w'), default=float)
