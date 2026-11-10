"""G-a.2 L3 (area -> sound), fixed 2026-11-03 in plan-G: our acoustic network, set like the Dresden printed models
(tract only: no nose, subglottis or side branches; hard walls, boundary-layer losses kept; glottis closed; lips
radiating), fed each vowel's area function from the 3D surface (g_dvtd). Its volume-velocity transfer U_lips / U_glottis
is compared with the measured one (and, for information, the 3D FEM one). Resonances R1-R3 = the first three
peaks above 100 Hz with >= 3 dB prominence of the 20 Hz-smoothed magnitude (same picker for all three curves).
Pass per vowel: R1, R2 within 5 %, R3 within 8 % of measured; per subject: >= 14 / 16 vowels. Nothing is fitted.
Output: renders/g_dvtd_l3.json, research/fig/g_dvtd_l3_s<n>.png. Run: python3 g_dvtd_l3.py"""
import os, json
import numpy as np
from scipy.signal import find_peaks
import phys_tract as PT, g_dvtd as G

HERE = os.path.dirname(os.path.abspath(__file__))
FMAX = 5000.0


def network(a, ds):
    """tract only: sections between the 2.5 mm cuts (area = mean of the two cuts), closed glottis end, lips radiating"""
    am = 0.5 * (a[:-1] + a[1:])
    net = PT.Network()
    t = net.add_tube('tract', np.maximum(am, 1e-3), ds, wall=True, perim=PT.perimeter_tract(am, np.full(len(am), ds)))
    keys = {'tract': t, 'lip_b': net.radiate(t[-1])}
    return net.arrays(), keys


def vvtf_ours(a, ds, n=1 << 17):
    arr, keys = network(a, ds)
    f, H = PT.transfer(arr, keys, n=n, rec='u', walls=False)     # hard walls; source = unit volume impulse at the glottis end
    return f, 10 ** (H / 20) / PT.FS_INT                       # source spectrum = FS_INT (unit volume impulse)


def smooth_db(f, mag, bw=20.0):
    df = f[1] - f[0]; k = max(1, int(round(bw / df)))
    m = 20 * np.log10(np.maximum(mag, 1e-12))
    return np.convolve(m, np.ones(k) / k, mode='same')


def resonances(f, mag, n=3):
    m = smooth_db(f, mag)
    sel = (f > 100) & (f < FMAX)
    fi = f[sel]; mi = m[sel]
    pk, _ = find_peaks(mi, prominence=3.0)
    return [float(fi[i]) for i in pk[:n]]


def main():
    out = {}
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    for subj in (1, 2):
        rows = {}
        fig, ax = plt.subplots(4, 4, figsize=(18, 13)); ax = ax.ravel()
        for j, v in enumerate(G.VOWELS):
            r = G.load(subj, v)
            fo, Ho = vvtf_ours(r['area'], G.STEP / 10.0)
            fm, Hm = G.vvtf(subj, v, 'measured')
            fc, Hc = G.vvtf(subj, v, 'calculated')
            Ro, Rm, Rc = resonances(fo, Ho), resonances(fm, Hm), resonances(fc, Hc)
            k = min(len(Ro), len(Rm), 3)
            err = [100 * (Ro[i] / Rm[i] - 1) for i in range(k)]
            lim = [5, 5, 8]
            ok = k == 3 and all(abs(e) <= l for e, l in zip(err, lim))
            rows[v] = dict(ours=[round(x) for x in Ro], measured=[round(x) for x in Rm], fem=[round(x) for x in Rc],
                           err_pct=[round(e, 1) for e in err], pass_=bool(ok), length_cm=round(float(r['s'][-1]), 2))
            print('s%d %-22s ours %s meas %s fem %s err %% %s %s' % (subj, v, rows[v]['ours'], rows[v]['measured'],
                  rows[v]['fem'], rows[v]['err_pct'], 'PASS' if ok else 'FAIL'), flush=True)
            sel = fm < FMAX
            ax[j].plot(fm[sel], smooth_db(fm, Hm)[sel], 'k', lw=0.8, label='measured')
            sel = fo < FMAX
            ax[j].plot(fo[sel], 20 * np.log10(Ho[sel]), 'r', lw=0.8, label='ours (3D areas)')
            ax[j].set_title('s%d %s' % (subj, v), fontsize=9); ax[j].set_ylim(-30, 50)
        ax[0].legend(fontsize=7)
        npass = sum(r_['pass_'] for r_ in rows.values())
        out['s%d' % subj] = dict(vowels=rows, n_pass=npass, need=14, pass_=npass >= 14)
        print('== s%d L3: %d / 16 vowels pass (need 14) -> %s' % (subj, npass, 'PASS' if npass >= 14 else 'FAIL'), flush=True)
        fig.tight_layout(); fig.savefig(os.path.join(HERE, '..', 'research', 'fig', 'g_dvtd_l3_s%d.png' % subj), dpi=55)
    json.dump(out, open(os.path.join(HERE, '..', 'renders', 'g_dvtd_l3.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
