"""M27 / R34 (2026-11-08): how fast and when the velum moves around nasals, MOCHA-TIMIT msak0 EMA velum coil (v, 500 Hz).
Lowering: previous vowel midpoint -> the coil's lowest point inside the nasal (m n ng); raising: that point -> next vowel
midpoint; movement >= 1 mm. Reports 10-90 % times and where the 10 % / 90 % points fall against the nasal's label edges.
Checks first: (a) lip / tip / dorsum closing times as M26 through the same code path; (b) coil lower in the nasal than at
the vowel midpoints around it. Statistics only (MOCHA non-commercial). Usage: python3 m27_mocha_velum.py"""
import os, sys, glob, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import m19_mocha_jaw as M
NAS = ('m', 'n', 'ng')
BAD_V = set()                                    # README v1.1: velar coil re-attached at 251 (discontinuity removed by the release)

def pts(x, t):
    a, b = x[0], x[-1]; s = np.sign(b - a) or 1.0; y = (x - a) * s; A = abs(b - a)
    i10 = int(np.argmax(y >= 0.1 * A)); i90 = int(np.argmax(y >= 0.9 * A))
    return t[i10], t[i90]

WIN = 0.30                                       # s: search window for the velum's own high point before / after the nasal

def path(xy, i, j):
    """2D distance of the coil from its position at i, over i..j (mm)."""
    return np.hypot(xy[i:j + 1, 0] - xy[i, 0], xy[i:j + 1, 1] - xy[i, 1])

def main2():
    """Reference = the coil's highest point within WIN before the nasal onset / after its offset (the vowels next to a
    nasal are nasalised, so their midpoints are already partway down: R34 check (b) 83 %)."""
    low, rai, sign = [], [], []
    for f in sorted(glob.glob(os.path.join(M.DATA, 'msak0_*.ema'))):
        lab = M.labels(f[:-4] + '.lab'); t, d = M.ema(f); xy = d['v']; v = xy[:, 1]
        at = lambda a: int(np.clip(round(a * M.FS), 0, len(t) - 1))
        for i in range(1, len(lab) - 1):
            a, b, p = lab[i]
            if p not in NAS: continue
            i1, j1 = at(a), at(b)
            if j1 - i1 < 2: continue
            k = i1 + int(np.argmin(v[i1:j1 + 1]))
            pv, nv = lab[i - 1][2], lab[i + 1][2]
            if pv not in NAS and pv not in ('sil', 'breath'):
                i0 = at(a - WIN); i0 = i0 + int(np.argmax(v[i0:i1 + 1])); sign.append(v[k] < v[i0] - 0.3)
                dd = path(xy, i0, k)
                if k - i0 > 3 and dd[-1] >= 1.0:
                    p10, p90 = pts(dd, t[i0:k + 1])
                    low.append(dict(t=p90 - p10, on10=p10 - a, on90=p90 - a, amp=dd[-1], ph=p))
            if nv not in NAS and nv not in ('sil', 'breath'):
                i2 = at(b + WIN); i2 = j1 + int(np.argmax(v[j1:i2 + 1])); sign.append(v[k] < v[i2] - 0.3)
                dd = path(xy, k, i2)
                if i2 - k > 3 and dd[-1] >= 1.0:
                    p10, p90 = pts(dd, t[k:i2 + 1])
                    rai.append(dict(t=p90 - p10, off10=p10 - b, off90=p90 - b, amp=dd[-1], ph=p))
    out = dict(source='MOCHA-TIMIT msak0 v1.1, velum coil, high-point reference (R34)')
    print('(b2) coil > 0.3 mm lower in the nasal than its high point within %.2f s: %.1f %% of %d' % (WIN, 100 * np.mean(sign), len(sign)))
    for nm, L, keys in (('lower', low, ('t', 'on10', 'on90', 'amp')), ('raise', rai, ('t', 'off10', 'off90', 'amp'))):
        for k in keys:
            out['%s|%s' % (nm, k)] = M.q([g[k] for g in L]); print(nm, k, 'p10/p25/p50/p75/p90/n', out['%s|%s' % (nm, k)])
        for ph in NAS:
            print('   ', nm, ph, 't', M.q([g['t'] for g in L if g['ph'] == ph]))
    json.dump(out, open(os.path.join(HERE, '..', 'renders', 'm27_mocha_velum_hp.json'), 'w'), indent=0)

def main():
    low, rai, chk, sign = [], [], dict(lips=[], tip=[], dorsum=[]), []
    for f in sorted(glob.glob(os.path.join(M.DATA, 'msak0_*.ema'))):
        base = os.path.basename(f)[:-4]; lab = M.labels(f[:-4] + '.lab'); t, d = M.ema(f)
        at = lambda a: int(np.clip(round(a * M.FS), 0, len(t) - 1))
        v = d['v'][:, 1]; ap = d['ul'][:, 1] - d['ll'][:, 1]
        for i in range(1, len(lab) - 1):
            (pa, pb, pv), (a, b, p), (na, nb, nv) = lab[i - 1], lab[i], lab[i + 1]
            for place, cs in M.PLACE.items():                         # (a) M26 closing through this path
                if p not in cs or (place == 'tip' and base in M.BAD_TT) or pv not in M.V_ALL: continue
                sig = -ap if place == 'lips' else d['tt'][:, 1] if place == 'tip' else d['td'][:, 1]
                i1, j1 = at(a), at(b)
                if j1 - i1 < 2: continue
                k = i1 + int(np.argmax(sig[i1:j1 + 1])); i0 = at(0.5 * (pa + pb))
                if k - i0 > 3 and sig[k] - sig[i0] >= 3: chk[place].append(M.rise(sig[i0:k + 1], t[i0:k + 1])[0])
            if p not in NAS: continue
            i1, j1 = at(a), at(b)
            if j1 - i1 < 2: continue
            k = i1 + int(np.argmin(v[i1:j1 + 1]))
            if pv in M.V_ALL:
                i0 = at(0.5 * (pa + pb)); sign.append(v[k] < v[i0])
                if k - i0 > 3 and v[i0] - v[k] >= 1.0:
                    p10, p90 = pts(v[i0:k + 1], t[i0:k + 1])
                    low.append(dict(t=p90 - p10, on10=p10 - a, on90=p90 - a, amp=v[i0] - v[k], ph=p, dur=b - a))
            if nv in M.V_ALL:
                i2 = at(0.5 * (na + nb)); sign.append(v[k] < v[i2])
                if i2 - k > 3 and v[i2] - v[k] >= 1.0:
                    p10, p90 = pts(v[k:i2 + 1], t[k:i2 + 1])
                    rai.append(dict(t=p90 - p10, off10=p10 - b, off90=p90 - b, amp=v[i2] - v[k], ph=p))
    out = dict(source='MOCHA-TIMIT msak0 v1.1, velum coil, 460 sentences (statistics only)')
    print('(a) closing 10-90 % via this path (M26: lips 0.04, tip 0.05, dorsum 0.04):',
          {k: M.q(x) for k, x in chk.items()})
    print('(b) coil lower in the nasal than at the neighbouring vowel midpoint: %.1f %% of %d' % (100 * np.mean(sign), len(sign)))
    for nm, L, keys in (('lower', low, ('t', 'on10', 'on90', 'amp', 'dur')), ('raise', rai, ('t', 'off10', 'off90', 'amp'))):
        for k in keys:
            out['%s|%s' % (nm, k)] = M.q([g[k] for g in L]); print(nm, k, 'p10/p25/p50/p75/p90/n', out['%s|%s' % (nm, k)])
        for ph in NAS:
            print('   ', nm, ph, 't', M.q([g['t'] for g in L if g['ph'] == ph]))
    json.dump(out, open(os.path.join(HERE, '..', 'renders', 'm27_mocha_velum.json'), 'w'), indent=0)

def seg_vel(xy, t, lo, hi, kpk, back):
    """Movement toward / away from kpk (the coil's lowest point): speed along the path; onset / offset where the speed
    falls below 20 % of its peak (standard kinematic marking), searched within [lo, hi]."""
    sp = np.hypot(np.gradient(xy[:, 0], t), np.gradient(xy[:, 1], t))
    vy = np.gradient(xy[:, 1], t)
    if back:          # lowering: velocity downward (vy < 0) between lo and kpk
        r = np.arange(lo, kpk + 1); m = r[np.argmax(-vy[r])]
    else:             # raising: upward between kpk and hi
        r = np.arange(kpk, hi + 1); m = r[np.argmax(vy[r])]
    pk = sp[m]; i = m
    while i > lo and sp[i] > 0.2 * pk: i -= 1
    j = m
    while j < hi and sp[j] > 0.2 * pk: j += 1
    return i, j, pk

def main3(WIN3=0.40):
    low, rai = [], []
    for f in sorted(glob.glob(os.path.join(M.DATA, 'msak0_*.ema'))):
        lab = M.labels(f[:-4] + '.lab'); t, d = M.ema(f); xy = d['v']; v = xy[:, 1]
        at = lambda a: int(np.clip(round(a * M.FS), 0, len(t) - 1))
        for q in range(1, len(lab) - 1):
            a, b, p = lab[q]
            if p not in NAS: continue
            i1, j1 = at(a), at(b)
            if j1 - i1 < 2: continue
            k = i1 + int(np.argmin(v[i1:j1 + 1]))
            pv, nv = lab[q - 1][2], lab[q + 1][2]
            if pv not in NAS and pv not in ('sil', 'breath'):
                i, j, pk = seg_vel(xy, t, at(a - WIN3), k, k, True)
                dd = path(xy, i, j)
                if j - i > 3 and dd[-1] >= 1.0:
                    p10, p90 = pts(dd, t[i:j + 1]); low.append(dict(t=p90 - p10, on10=p10 - a, on90=p90 - a, amp=dd[-1], v=pk / 10))
            if nv not in NAS and nv not in ('sil', 'breath'):
                i, j, pk = seg_vel(xy, t, k, at(b + WIN3), k, False)
                dd = path(xy, i, j)
                if j - i > 3 and dd[-1] >= 1.0:
                    p10, p90 = pts(dd, t[i:j + 1]); rai.append(dict(t=p90 - p10, off10=p10 - b, off90=p90 - b, amp=dd[-1], v=pk / 10))
    out = dict(source='MOCHA-TIMIT msak0 v1.1, velum coil, 20 %%-peak-speed marking, window %.2f s (R34)' % WIN3)
    for nm, L, keys in (('lower', low, ('t', 'on10', 'on90', 'amp', 'v')), ('raise', rai, ('t', 'off10', 'off90', 'amp', 'v'))):
        for kk in keys:
            out['%s|%s' % (nm, kk)] = M.q([g[kk] for g in L]); print('[w%.2f]' % WIN3, nm, kk, out['%s|%s' % (nm, kk)])
    return out

if __name__ == '__main__':
    main(); main2()
    for w in (0.3, 0.4, 0.6):
        o = main3(w)
    json.dump(o, open(os.path.join(HERE, '..', 'renders', 'm27_mocha_velum_vel.json'), 'w'), indent=0)
