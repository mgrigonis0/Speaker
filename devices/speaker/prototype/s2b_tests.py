"""S2b pass tests: Story & Titze three-mass body-cover folds under Titze & Story (2002) muscle rules,
Titze (2002) intraglottal pressures, nonlinear interactive flow, lungs, inside the S1 network.
Writes ../renders/s2b_tests.json. Criteria from research/notes/engine-architecture.md (S2)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_glottis as G
from s2_tests import metrics, ramp, arr, keys, FS

DEF = dict(act=0.2, ata=0.2, alc=0.5)


def go(Pl_cm, dur=0.6, ach=0.0, x0=None, **mus):
    m = dict(DEF, **mus); n = int(dur * FS)
    out, Ug, Ag, Ps, x1, x2 = G.run_bcm(arr, keys, dur, Pl_cm * G.CMH2O * ramp(n), x0=x0, ach=ach, **m)
    r = metrics(out, Ug, Ag, Ps, ach)
    r['params'] = dict(zip(['m1', 'm2', 'M', 'k1', 'k2', 'K', 'kc'],
                           [round(float(v), 5) for v in G.ts_rules(m['act'], m['ata'], m['alc'])[:7]]))
    return r


def threshold(**mus):
    m = dict(DEF, **mus)
    dur = 4.0; n = int(dur * FS); t = np.arange(n) / FS
    Pl = np.where(t < 2.0, 10.0 * t / 2.0, 10.0 * (4.0 - t) / 2.0) * G.CMH2O
    out, Ug, Ag, Ps, x1, x2 = G.run_bcm(arr, keys, dur, Pl, **m)
    hop = int(0.01 * FS); env = []
    for i in range(0, n - 2 * hop, hop):
        seg = Ag[i:i + 2 * hop]; env.append((Ps[i:i + 2 * hop].mean() / G.CMH2O, seg.max() - seg.min()))
    env = np.array(env); ref = np.max(env[:, 1])
    up = env[: len(env) // 2]; dn = env[len(env) // 2:]
    on = up[np.argmax(up[:, 1] > 0.1 * ref), 0]
    off = dn[np.nonzero(dn[:, 1] > 0.1 * ref)[0][-1], 0]
    return dict(onset_psub_cmH2O=round(float(on), 2), offset_psub_cmH2O=round(float(off), 2))


def summary(sweep, onset):
    osc = [v for v in sweep.values() if v['oscillates']]
    ps = np.array([v['psub_cmH2O'] for v in osc]); spl = np.array([v['spl_30cm'] for v in osc])
    f0 = np.array([v['f0'] for v in osc]); tl = np.array([v['tilt'] for v in osc])
    ex = np.clip(ps - onset, 0.1, None)
    return dict(spl_db_per_doubling_psub=round(float(np.polyfit(np.log2(ps), spl, 1)[0]), 2),
                spl_db_per_doubling_excess_over_onset=round(float(np.polyfit(np.log2(ex), spl, 1)[0]), 2),
                f0_hz_per_cmH2O=round(float(np.polyfit(ps, f0, 1)[0]), 2),
                tilt_db_per_spl_db=round(float(np.polyfit(spl, tl, 1)[0]), 2))


def main():
    res = {}
    res['T1_baseline_a_8cmH2O'] = go(8.0)
    res['T2_phonation_threshold'] = dict(threshold(), target='onset ~3-5 cmH2O, offset below onset')
    sw = {p: go(float(p)) for p in (4, 6, 8, 11, 16, 22)}
    res['T3_pressure_sweep'] = {str(k): v for k, v in sw.items()}
    res['T3_summary'] = dict(summary(sw, res['T2_phonation_threshold']['onset_psub_cmH2O']),
                             target='SPL +8-9 dB/doubling of excess; F0 0.5-6 Hz/cmH2O; tilt/dB 0.75-0.99')
    res['T4_CT_sweep'] = {f'act{a}': go(8.0, act=a) for a in (0.0, 0.2, 0.4, 0.6, 0.8)}
    res['T5_TA_sweep'] = {f'ata{a}': go(8.0, ata=a) for a in (0.0, 0.2, 0.4, 0.6)}
    res['T6_LCA_sweep'] = {f'alc{a}': go(8.0, alc=a) for a in (0.3, 0.4, 0.5, 0.6, 0.8)}
    res['T7_breathy_chink'] = {f'chink{c}': go(8.0, ach=c, alc=0.4) for c in (0.0, 0.03, 0.06)}
    json.dump(res, open(os.path.join(HERE, '..', 'renders', 's2b_tests.json'), 'w'), indent=1)
    return res


if __name__ == '__main__':
    r = main()
    keep = ('oscillates', 'f0', 'closed_quotient', 'mean_flow', 'ac_flow', 'mfdr', 'speed_quotient', 'Ag_max',
            'psub_cmH2O', 'spl_30cm', 'tilt', 'h1_h2')
    for k, v in r.items():
        if all(isinstance(x, dict) for x in v.values()):
            print(k)
            for kk, vv in v.items():
                print('  ', kk, {a: b for a, b in vv.items() if a in keep})
        else:
            print(k, {a: b for a, b in v.items() if a in keep or a not in ('params',)})
