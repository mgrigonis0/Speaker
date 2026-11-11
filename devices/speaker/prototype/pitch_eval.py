"""P3: per vowel, ours - the singer's own pitch (cents), for a render tag on the fast men / fast women phrases"""
import sys, os, json, numpy as np, parselmouth
import yardsticks as Y, human_bench as HB, bench
def tr(x, sr, hi):
    p = parselmouth.Sound(x, sr).to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=hi); return p.xs(), p.selected_array['frequency']
def ev(tag, phrases):
    R = []
    for f, i in phrases:
        fn = bench.fn_of(f, i, tag); J, seg = Y.load(fn); hi = 2 * HB.f0_hi(f) if f.split('_')[0] in HB.WOMEN else 500
        so, xo = HB.read_wav(os.path.join(HB.REN, fn + '.wav')); sm, xm = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (f, i)))
        To, Tm = tr(xo, so, hi), tr(xm, sm, hi)
        for (_, k), v in Y.pitch_diff(seg, To, Tm).items():
            a, b, p = seg[k]; m = (Tm[0] >= a) & (Tm[0] < b) & (Tm[1] > 0); R.append((float(np.median(Tm[1][m])), v['cents']))
    R = np.array(R); E = np.abs(R[:, 1])
    return dict(n=len(E), median=float(np.median(R[:, 1])), abs_median=float(np.median(E)), p90=float(np.percentile(E, 90)), over50=float(np.mean(E > 50)), rows=R.tolist())
if __name__ == '__main__':
    out = {}
    for tag, ph in (('s1_c2_asp9', bench.FAST), ('p3_fix3', bench.FAST), ('w1_fast', bench.FAST_W), ('p3_fix3_w', bench.FAST_W)):
        r = ev(tag, ph); out[tag] = {k: v for k, v in r.items() if k != 'rows'}
        print('%-11s n %3d  ours - singer median %+5.0f cents  |.| median %4.0f  p90 %4.0f  > 50 cents %3.0f%%' % (tag, r['n'], r['median'], r['abs_median'], r['p90'], 100 * r['over50']))
        if tag.endswith('_w') or tag == 'p3_fix3':
            R = np.array(r['rows'])
            for lo, hi in ((0, 200), (200, 300), (300, 400), (400, 900)):
                s = R[(R[:, 0] >= lo) & (R[:, 0] < hi)]
                if len(s): print('     her/his note %3d-%3d Hz: n %3d, median %+5.0f cents, > 50: %3.0f%%' % (lo, hi, len(s), np.median(s[:, 1]), 100 * np.mean(np.abs(s[:, 1]) > 50)))
    json.dump(out, open('../research/runs/p3/eval.json', 'w'), indent=1)
