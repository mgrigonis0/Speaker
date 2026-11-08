"""Routine 1 (2026-11-02, Stage B audit): consonants as the singer plays them in the lyric (our vowel substrate,
singer's lower tract, phrase grid length, closures floored at A_CLOSED with the lips radiating, Story's port areas),
against the same targets as sb_consonant_check (which tested Story's own Table I context, lips shut).
Frames are taken at the middle of each consonant hold.
Usage (from prototype/): python3 r1b_cons_in_context.py   -> ../renders/r1b_cons_in_context.json"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import articulate as AR, phys_tract as P

N = 1 << 17
A_CLOSED = 0.01


def tf(A, L, vp, Lgrid=None):
    """as the singer plays a frame: the network is built on the phrase grid, then the tract sections get the frame's
    areas (closures floored at A_CLOSED), its own section length and perimeters (no resampling of the frame)"""
    if Lgrid is None:
        arr, k = P.build_voice(np.maximum(A, A_CLOSED), L, sub=False, glottis=False, nose=True, vp_area=max(vp, 1e-6))
    else:
        # R28 (2026-11-08): only the section COUNT comes from the grid; every tract section is overwritten below. The old
        # call passed the phrase's mean length, whose rounding (L / 0.4) gave 47 sections against the frame's 46 once
        # R25 moved the mean to 18.625 cm. Build with exactly len(A) sections (len(A) * 0.4 cm rounds back to len(A)).
        arr, k = P.build_voice(np.maximum(A, A_CLOSED), len(A) * 0.4, sub=False, glottis=False, nose=True, vp_area=max(vp, 1e-6))
        ts = k['tract']; assert len(ts) == len(A)
        arr['A'][ts] = np.maximum(A, A_CLOSED); arr['dx'][ts] = L / len(A)
        arr['S'][ts] = P.perimeter_tract(arr['A'][ts], L / len(A))
    src = np.zeros(N); src[0] = P.FS_INT
    out = P.simulate(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                     arr['bt'], arr['bA'], arr['blen'], N, k['tract'][0], src, np.zeros(N), 8 * 980.0,
                     k['tract'][len(k['tract']) // 2], k.get('lip_b', -1), getattr(P, 'VISC_EFF', P.VISC_F), P.FS_INT, 1.0, 1.0)[0]
    f = np.fft.rfftfreq(N, 1 / P.FS_INT); H = 20 * np.log10(np.abs(np.fft.rfft(out)) + 1e-20)
    return f, H


def bark(f):
    return 13 * np.arctan(0.00076 * f) + 3.5 * np.arctan((f / 7500.0) ** 2)


def run(save=True):
    import shipping as SH
    art = SH.build(AR.LYRIC, 100); L = float(art['L']); R = {}
    for j, (k, nm, t0, t1, ph) in enumerate(art['events']):
        if k not in ('nasal', 'liquid'):
            continue
        i = min(int(0.5 * (t0 + t1) * 100), art['n_chunks'] - 1)
        if 'lens' in art:                       # after the Routine 1 fix: frames on the grid at their own length
            f, H = tf(art['areas'][i], float(art['lens'][i]), float(art['vp'][i]), L)
        else:
            f, H = tf(art['areas'][i], L, float(art['vp'][i]))
        pk = P.peaks(f, H, 100, 4000, 4); dp = P.dips(f, H, 400, 5000)
        e = dict(phone=ph, t=round(0.5 * (t0 + t1), 3), vp=round(float(art['vp'][i]), 3), min_area=round(float(np.min(art['areas'][i])), 4),
                 peaks=[round(p[0]) for p in pk], dips=[round(x) for x in dp][:4])
        if k == 'liquid' and len(pk) > 2:
            e['F3_minus_F2_bark'] = round(float(bark(pk[2][0]) - bark(pk[1][0])), 2)
        R[f'{j}_{ph}'] = e; print(j, e, flush=True)
    if save:
        json.dump(R, open('../renders/r1b_cons_in_context.json', 'w'), indent=1)
    return R


if __name__ == '__main__':
    run()
