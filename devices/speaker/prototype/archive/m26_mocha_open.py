"""M26 / R24 (2026-11-08): MOCHA-TIMIT msak0 EMA, consonant gesture times INTO and OUT OF the constriction, per place.
Closing: as M19 (previous vowel midpoint -> the articulator's peak inside the consonant), validated against M19.
Opening: the articulator's peak inside the consonant -> the next vowel's midpoint (consonant followed by a vowel).
10-90 % time of each movement (s), movements >= 3 mm only. Statistics only (MOCHA non-commercial).
Usage: python3 m26_mocha_open.py -> ../renders/m26_mocha_open.json"""
import os, sys, glob, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import m19_mocha_jaw as M

def main():
    G = []
    for f in sorted(glob.glob(os.path.join(M.DATA, 'msak0_*.ema'))):
        base = os.path.basename(f)[:-4]; lab = M.labels(f[:-4] + '.lab'); t, d = M.ema(f)
        at = lambda a: int(np.clip(round(a * M.FS), 0, len(t) - 1))
        ap = d['ul'][:, 1] - d['ll'][:, 1]
        for i in range(1, len(lab) - 1):
            (pa, pb, pv), (a, b, p), (na, nb, nv) = lab[i - 1], lab[i], lab[i + 1]
            for place, cs in M.PLACE.items():
                if p not in cs or (place == 'tip' and base in M.BAD_TT): continue
                sig = -ap if place == 'lips' else d['tt'][:, 1] if place == 'tip' else d['td'][:, 1]
                i1, j1 = at(a), at(b)
                if j1 - i1 < 2: continue
                k = i1 + int(np.argmax(sig[i1:j1 + 1]))
                if pv in M.V_ALL:
                    i0 = at(0.5 * (pa + pb))
                    if k - i0 > 3 and sig[k] - sig[i0] >= 3:
                        G.append(dict(place=place, dir='close', t=M.rise(sig[i0:k + 1], t[i0:k + 1])[0]))
                if nv in M.V_ALL:
                    i2 = at(0.5 * (na + nb))
                    if i2 - k > 3 and sig[k] - sig[i2] >= 3:
                        G.append(dict(place=place, dir='open', t=M.rise(sig[k:i2 + 1], t[k:i2 + 1])[0]))
    out = dict(source='MOCHA-TIMIT msak0, EMA 500 Hz, 460 sentences (statistics only)')
    for place in M.PLACE:
        for dr in ('close', 'open'):
            out['t1090_s|%s|%s' % (place, dr)] = M.q([g['t'] for g in G if g['place'] == place and g['dir'] == dr])
            print(place, dr, 'p10/p25/p50/p75/p90/n', out['t1090_s|%s|%s' % (place, dr)])
    json.dump(out, open(os.path.join(HERE, '..', 'renders', 'm26_mocha_open.json'), 'w'), indent=0)

if __name__ == '__main__':
    main()
