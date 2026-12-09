"""lr1 research R2: the humanising factors from the literature, measured the same way on the real singers (VocalSet Row,
straight takes, d105 alignment) and ours (a Row bench, default today3). Per singer the median; per voice the median
across singers [q1 q3].
  overshoot      after a note change (next vowel's onset), the largest pass beyond the new note's settled pitch, in
                 the direction of the change, within 300 ms (cents; Saitou 2005)
  overshoot_ms   when that peak comes (ms after the onset)
  preparation    before the change, the largest dip away from the new note in the old note's last 150 ms (cents)
  fine           f0's fluctuation above 10 Hz in vowels (cents sd; Saitou 2005: about 20 cents)
  src_var        how much the voice quality moves from vowel to vowel: sd across the line's vowels of H1-H2 (dB; Klatt
                 and Klatt 1990: a voice with no variation in quality sounds less natural)
  tilt_var       sd across vowels of the 2-4 kHz vs 0.5-1 kHz level (dB)
  level_range    the line's loudness range across vowels (dB, 90-10 %)
    python3 -I factors.py [TAG]"""
import sys, json, glob
import numpy as np, soundfile as sf, pyworld as pw
from scipy.signal import resample_poly, butter, sosfiltfilt
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split()); FS = 24000


def one(wav, ph):
    y, sr = sf.read(wav); y = y.mean(1) if y.ndim > 1 else y; y = resample_poly(y, FS, sr).astype(np.float64)
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=1000, frame_period=5.0); sp = pw.cheaptrick(y, f0, t, FS)
    fr = np.linspace(0, FS / 2, sp.shape[1]); c = np.where(f0 > 0, 1200 * np.log2(np.maximum(f0, 1) / 55), np.nan)
    vw = [q for q in ph if q[0] in VOW]; R = dict(overshoot=[], overshoot_ms=[], preparation=[], fine=[], h=[], tilt=[], lev=[])
    for k, v in enumerate(vw):
        a, b = int(v[2] / 0.005), int(v[3] / 0.005); seg = c[a:b]
        if b - a < 12 or np.isnan(seg).mean() > 0.3: continue
        settled = np.nanmedian(c[a + (b - a) // 2:b])
        if k > 0:
            p = vw[k - 1]; pa, pb = int(p[2] / 0.005), int(p[3] / 0.005); prev = np.nanmedian(c[pa + (pb - pa) // 2:pb])
            d = settled - prev
            if abs(d) > 50 and not np.isnan(d):
                w = c[a:min(b, a + 60)] - settled; s = np.sign(d)
                if np.isfinite(w).any():
                    j = int(np.nanargmax(s * w)); R['overshoot'].append(max(0.0, s * w[j])); R['overshoot_ms'].append(j * 5)
                q = c[max(pa, a - 30):a] - prev
                if np.isfinite(q).any(): R['preparation'].append(max(0.0, float(np.nanmax(-s * q))))
        vv = seg[np.isfinite(seg)]
        if len(vv) > 30:
            hp = sosfiltfilt(butter(2, 10, 'high', fs=200, output='sos'), vv); R['fine'].append(float(np.std(hp[5:-5])))
        mid = slice(a + (b - a) // 4, b - (b - a) // 4); F = np.nanmedian(f0[mid][f0[mid] > 0]) if (f0[mid] > 0).any() else np.nan
        S = sp[mid].mean(0)
        if np.isfinite(F):
            pk = lambda k_: 10 * np.log10(S[np.argmin(np.abs(fr - k_ * F))] + 1e-20)
            R['h'].append(pk(1) - pk(2))
        R['tilt'].append(10 * np.log10(S[(fr >= 2000) & (fr < 4000)].mean() + 1e-20) - 10 * np.log10(S[(fr >= 500) & (fr < 1000)].mean() + 1e-20))
        R['lev'].append(10 * np.log10(np.mean(y[int(v[2] * FS):int(v[3] * FS)] ** 2) + 1e-20))
    md = lambda x: float(np.median(x)) if len(x) else np.nan
    return dict(overshoot=md(R['overshoot']), overshoot_ms=md(R['overshoot_ms']), preparation=md(R['preparation']), fine=md(R['fine']),
                src_var=float(np.std(R['h'])), tilt_var=float(np.std(R['tilt'])), level_range=float(np.percentile(R['lev'], 90) - np.percentile(R['lev'], 10)))


def sets(tag):
    fs = sorted(glob.glob('/home/claude/data/d105/vs_*_straight.json')) if tag == 'real' else sorted(glob.glob('/home/claude/data/d108%s/ours_*.json' % tag))
    out = {'male': [], 'female': []}
    for jf in fs:
        d = json.load(open(jf))
        if not d['phrases']: continue
        s = d['take']['singer']; out['female' if 'female' in s else 'male'].append(one(d['take']['f'], [q for p in d['phrases'] for q in p['ph']]))
    return out


if __name__ == '__main__':
    tag = sys.argv[1] if len(sys.argv) > 1 else '_today3'; A = sets('real'); B = sets(tag)
    for sex in ('male', 'female'):
        for k in A[sex][0]:
            r = np.array([x[k] for x in A[sex]]); o = np.array([x[k] for x in B[sex]])
            print('%-6s %-13s real %7.1f [%6.1f %6.1f]   ours %7.1f [%6.1f %6.1f]' % (sex, k, np.nanmedian(r), np.nanpercentile(r, 25), np.nanpercentile(r, 75), np.nanmedian(o), np.nanpercentile(o, 25), np.nanpercentile(o, 75)), flush=True)
