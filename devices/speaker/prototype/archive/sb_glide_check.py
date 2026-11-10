"""Stage B: glides /w/, /j/ as played in words (frames from articulate.build at mid-hold, phrase grid, own length),
against Espy-Wilson (1992): /w/ is an extreme /u/ (F1 and F2 lower than /u/), /j/ an extreme /i/ (F1 lower than
/i/, F2 or F3 higher). Our /u/, /i/ are the same articulator's vowels as played.
Usage (from prototype/): python3 sb_glide_check.py  -> ../renders/sb_glide_check.json"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import articulate as AR, lyrics as LY
from r1b_sung_vowels import formants


def run(save=True):
    sy = LY.parse('away a-yah[AH0 Y AA1] ooh ee', [(50, 0.5)] * 6)
    art = AR.build(sy, 100); n = art['n_grid']
    ref = {v: formants(*AR.vowel_area(v, n)) for v in ('uu', 'ii')}
    R = dict(ref={v: [round(x) for x in f] for v, f in ref.items()}, glides={})
    ok = True
    for k, nm, t0, t1, ph in art['events']:
        if k != 'glide':
            continue
        i = min(int(0.5 * (t0 + t1) * 100), art['n_chunks'] - 1)
        f = formants(art['areas'][i], float(art['lens'][i]))
        if nm == 'w':
            p = f[0] < ref['uu'][0] and f[1] < ref['uu'][1]
        else:
            p = f[0] < ref['ii'][0] and (f[1] > ref['ii'][1] or f[2] > ref['ii'][2])
        ok &= bool(p)
        R['glides'][f'{ph}@{t0:.2f}'] = dict(F=[round(x) for x in f], min_area=round(float(art['areas'][i].min()), 3), pass_=bool(p))
        print(ph, [round(x) for x in f], 'ref', R['ref']['uu' if nm == 'w' else 'ii'], 'pass' if p else 'FAIL', flush=True)
    R['all_pass'] = bool(ok)
    if save:
        json.dump(R, open('../renders/sb_glide_check.json', 'w'), indent=1)
    return R


if __name__ == '__main__':
    run()
