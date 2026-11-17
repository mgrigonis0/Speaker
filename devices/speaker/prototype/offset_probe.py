"""D5 (2026-11-18): the pitch at the end of voicing (the user's "wobble"). Measurement only.
For every vowel directly followed by a voiceless obstruent: F0 (Praat, 10 ms) over the vowel; the rise = the highest F0
in the last 60 ms of voicing (inside the vowel and up to 40 ms into the consonant, voiced frames only) in cents re the
median F0 of the vowel's middle half. Men: the six atlas men's NUS sung files. Ours: the fast bench's renders of a tag
(man-timed) and the typed lines.
    python3 offset_probe.py TAG
"""
import os, sys, glob, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB
VL = ('p', 't', 'k', 's', 'sh', 'f', 'th', 'ch', 'hh')


def rises(path, seg):
    s = parselmouth.Sound(path); P = s.to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=600)
    t = P.xs(); f = P.selected_array['frequency']
    out = []
    for i in range(len(seg) - 1):
        a, b, p = seg[i]; q = seg[i + 1][2]
        if p not in HB.VOWELS or q not in VL or b - a < 0.12 or abs(seg[i + 1][0] - b) > 0.01: continue
        mid = (t > a + 0.25 * (b - a)) & (t < b - 0.25 * (b - a)) & (f > 0)
        end = (t > b - 0.06) & (t < b + 0.04) & (f > 0)
        if mid.sum() < 3 or end.sum() < 1: continue
        m = np.median(f[mid])
        out.append(dict(rise=float(1200 * np.log2(f[end].max() / m)), fall=float(1200 * np.log2(f[end].min() / m)), v=p, c=q))
    return out


def men():
    import atlas as AT
    R = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        w = os.path.join(HB.NUS_WAV, name + '.wav')
        if not os.path.exists(w): continue
        seg = [s for s in HB.labels(name) if s[2] not in ('sil', 'sp')]
        R += rises(w, seg)
    return R


def ours_bench(tag):
    import bench as BE
    R = []
    for name, idx in BE.FAST:
        fn = os.path.join(HB.REN, 'hb_%s_p%02d_%s' % (name, idx, tag))
        J = json.load(open(fn + '.json')); seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        R += rises(fn + '.wav', seg)
    return R


def summary(name, R):
    r = np.array([x['rise'] for x in R])
    print('%-12s n %3d  rise median %5.0f  p75 %5.0f  p90 %5.0f  max %5.0f cents; > 100 cents: %3.0f %%' % (
        name, len(r), np.median(r), np.percentile(r, 75), np.percentile(r, 90), r.max(), 100 * np.mean(r > 100)))
    return dict(n=len(r), median=float(np.median(r)), p75=float(np.percentile(r, 75)), p90=float(np.percentile(r, 90)), max=float(r.max()))


if __name__ == '__main__':
    tag = sys.argv[1]
    out = dict(men=summary('men', men()), ours=summary('ours ' + tag, ours_bench(tag)))
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd5'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd5', 'offset_%s.json' % tag), 'w'), indent=1)
