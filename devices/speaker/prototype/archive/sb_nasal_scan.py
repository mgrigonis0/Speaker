"""Stage B nasal N1: which anatomical setting moves the nasal murmur N1 (target 250-300 Hz; ours 324-335 for /n ng/)?
Frames as played (r1b_cons_in_context.tf); one setting changed at a time: nasal tract length, velum attachment
(fraction of the tract), nasal cross-section scale, sinuses off.
Usage (from prototype/): python3 sb_nasal_scan.py -> ../renders/sb_nasal_scan.json"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import articulate as AR, phys_tract as P, r1b_cons_in_context as RC

ORIG_NASAL = P.nasal
SET = dict(len=11.0, vel=0.55, scale=1.0, sinus=True)


def nasal_var(net, velum_sec, vp_area, sex='male'):
    s = 1.0
    prof = np.array([2.5, 2.8, 2.4, 1.8, 1.6, 1.8, 2.2, 2.4, 2.0, 1.6, 1.4]) * SET['scale']
    a, d = P.resample_area(prof, SET['len'])
    xp = np.linspace(0, 1, len(a)); per = 6.0 + 9.0 * np.sin(np.pi * np.clip((xp - 0.1) / 0.75, 0, 1))
    idx = net.add_tube('nasal', a, d, wall=True, perim=per * np.sqrt(SET['scale']))
    net.port(velum_sec, idx[0], max(vp_area, P.VP_CLOSED), 0.5); net.radiate(idx[-1])
    if SET['sinus']:
        for name, pos, a_n, l_n, f_target in (('maxillary', 0.55, 0.05, 0.5, 450.0), ('frontal', 0.75, 0.04, 1.0, 1000.0),
                                              ('sphenoidal', 0.25, 0.06, 0.4, 1500.0)):
            V = a_n / l_n * (P.C / (2 * np.pi * f_target)) ** 2
            cav = net.add_tube('sinus_' + name, [V] * 5, 0.2, wall=False)
            net.port(idx[int(pos * (len(idx) - 1))], cav[0], a_n, l_n)
    return idx


def n1(art, L, phones=('N', 'NG', 'M')):
    out = {}
    for j, (k, nm, t0, t1, ph) in enumerate(art['events']):
        if ph in phones and ph not in out:
            i = min(int(0.5 * (t0 + t1) * 100), art['n_chunks'] - 1)
            f, H = RC.tf(art['areas'][i], float(art['lens'][i]), float(art['vp'][i]), L)
            out[ph] = round(P.peaks(f, H, 100, 4000, 4)[0][0])
    return out


if __name__ == '__main__':
    art = AR.build(AR.LYRIC, 100); L = float(art['L'])
    P.nasal = nasal_var
    src = open(P.__file__).read()
    R = {}
    for key, vals in (('base', [None]), ('len', [12.0, 13.0]), ('vel', [0.5, 0.45]), ('scale', [0.8, 1.25]), ('sinus', [False])):
        for v in vals:
            SET.update(len=11.0, vel=0.55, scale=1.0, sinus=True)
            if v is not None:
                SET[key] = v
            # velum attachment: patch the fraction used by build_voice
            P._VEL = SET['vel']
            r = n1(art, L); R[f'{key}={v}'] = r; print(key, v, r, flush=True)
    json.dump(R, open('../renders/sb_nasal_scan.json', 'w'), indent=1)
