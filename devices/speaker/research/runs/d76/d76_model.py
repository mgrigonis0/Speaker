"""d76: our vibrato through the same measure as the men's (d76_men.notes): one line of 16 held "ah" notes, 1.4 s each,
pitches walking 45..55, the Vibrato depth set to the fit men's median extent (the shape is compared, the depth is the
user's knob). Per note seeds are the planner's own (fixed): a setting always gives the same render."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'd74'))
import d74_model as M
import d76_men as V
PITCH = [45, 47, 48, 50, 52, 53, 55, 53, 52, 50, 48, 47, 45, 48, 52, 55, 50, 45, 52, 48]; DUR = 1.4


def render(p, depth):
    M.set_params({**p, 'VIB2_EXT': depth, 'SINGJAW': 0.0}); os.chdir(M.PROTO)
    try:
        y, sr, art, _ = M.voice.sing(' '.join(['x[AA]'] * len(PITCH)), [(m, DUR) for m in PITCH])
    finally:
        os.chdir(M.cwd)
    return np.asarray(y, float), sr, art


def notes(p, depth):
    """per note from the plan's note times (the men's spans come from their pitch: our notes carry the planner's own
    attacks and wander (d40), which break a semitone test, so the plan's boundaries are used; the same vib())"""
    y, sr, art = render(p, depth); xs, f = V.S.f0_track(y, sr); out = []
    ed = np.r_[0.0, np.cumsum([d for m, d in art['notes']])]; vts = [t for t, v in art['vowel_targets']]
    for i in range(len(PITCH)):
        a = next((t for t in vts if ed[i] - 1e-6 <= t < ed[i + 1]), ed[i]); b = min(ed[i + 1], a + DUR) - 0.05
        r = V.S.vib(xs, f, a, b, None)
        if r is not None and np.isfinite(r['rate']): out.append({k: v for k, v in r.items() if k != 'note'})
    return out


if __name__ == '__main__':
    import time; t = time.time(); L = notes({}, 80.0)
    q = lambda k: np.nanmedian([r[k] for r in L])
    print(len(L), 'rate %.2f ext %.0f per_cv %.2f ext_cv %.2f onset %.2f' % (q('rate'), q('ext'), q('per_cv'), q('ext_cv'), q('onset')), '%.0fs' % (time.time() - t))
