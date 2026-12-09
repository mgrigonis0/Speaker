"""d53 (stage 1 of the brain): one way in. Text + notes -> the brain (the motor plan: what the articulators, velum, folds
and breath do) -> the body (the tract's shape from those movements, then the physical tube) -> sound.

    import voice
    y, sr, art, M = voice.sing("Give me the moon", [(50, 0.347)] * 4)
    y, sr, art, M = voice.sing(text, notes, brain=fn)      # fn(M) -> M': a brain that changes the motor plan
    voice.save_motor(M, 'plan.pkl'); M = voice.load_motor('plan.pkl'); y, sr, art = voice.sing_motor(M)

The rule-based plan (score.build_motor) is today's brain; a trained one replaces or corrects it at the same point (the
motor plan's fields: score.MOTOR_FIELDS). The pitch path (the notes' shaping, vibrato, the ear's correction) is the
brain's too and stays as line_probe.render_ours had it (same steps, same numbers: bit-identical).
    python3 voice.py "text" midi dur [out.wav]       (one note per syllable, all on midi, dur s each)"""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def plan(text, notes):
    """text + notes [(midi, s) per syllable] -> the motor plan (today's rule-based brain)"""
    import lyrics as LY, score as SC, v2
    return SC.build_motor(LY.parse(text, notes), v2.CPS)


def sing_motor(M, f0=None):
    """the motor plan -> (sound, rate, the body's plan). f0: Hz per control frame to sing instead of the notes' shaped
    pitch (None = the notes, as render_ours)."""
    import score as SC, v2
    art = SC.body_geometry(M)
    nf = len(art['lens']); cps = v2.CPS; tt = np.arange(nf) / cps
    t = 0.0
    if f0 is None:
        f0 = np.zeros(nf)
        for m, d in art['notes']:
            f0[tt >= t] = 440.0 * 2 ** ((m - 69) / 12); t += d
        if SC.F0SHAPE2:                                    # d47: re-fitted on 4 300 sung changes, + fresh starts
            f0 = SC.note_f0_2(art['notes'], nf, cps, art.get('vowel_targets'))
        elif SC.F0SHAPE:                                   # d38: the change placed / shaped as sung
            f0 = SC.note_f0(art['notes'], art['events'], nf, cps, art.get('_sylls'))
        fv = SC.vibrato(f0, art['notes'], cps)             # d34: SPEAKER_VIB (off: f0 unchanged)
        fv = SC.organic_pitch(fv, art['notes'], art['vowel_targets'], cps)   # d40: SPEAKER_ORGANIC (off: unchanged)
        fv = SC.fine_fluct(fv, cps)                         # lr1: SPEAKER_FINE_C (off: unchanged)
    else:
        f0 = np.asarray(f0, float); t = sum(d for m, d in art['notes']); fv = f0
    N = int(nf / cps * v2.FS)
    hv = [(a, b) for k_, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    areas = np.asarray(art['aopen'], float); Pl = SC.breath(f0, cps, N, t_voice=art.get('t_voice'))   # d40: PREPHON
    if SC.PL_HOOK is not None:                             # lr1 (copy synthesis): the lung pressure, re-shaped by a caller
        Pl = SC.PL_HOOK(np.asarray(Pl, float))
    v2.LAB_SPANS = [(a, b) for k_, ph, a, b, p in art['events'] if ph in ('f', 'v')]     # d37: V2_LABDENT
    v2.LAT_SPANS = [(a, b) for k_, ph, a, b, p in art['events'] if b > a and ph.lower() in ('l', 'lx')]     # d66: V2_LATERAL
    v2.LEAK_SPANS = [(a, b) for k_, ph, a, b, p in art['events'] if b > a and ph in ('s', 'z')]     # d71: V2_LEAK
    go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f, Pl,
                            teeth=art['teeth'], holds=hv, releases=art.get('releases'))
    cmd = SC.pitch_command(fv, areas, art['lens'], cps)
    (y, ug, ag), _ = SC.ear(go, cmd, fv, tt < t, cps, 400.0)
    if SC.INHALE > 0:
        y = np.r_[SC.inhale(art), np.asarray(y, float)]
    return y, getattr(v2, 'SR', 44100), art


def sing(text, notes, brain=None, f0=None):
    """text + notes -> (sound, rate, the body's plan, the motor plan). brain(M) -> M' changes the plan first."""
    M = plan(text, notes)
    if brain is not None:
        M = brain(M)
    elif os.environ.get('SPEAKER_VBRAIN'):
        # d53: the trained velum (d53_vbrain.py's theta file) in place of the plan's velum rules (off: the rules)
        import json, d53_vbrain as VB
        M = VB.velum(M, json.load(open(os.environ['SPEAKER_VBRAIN']))['theta'])
    y, sr, art = sing_motor(M, f0=f0)
    return y, sr, art, M


def save_motor(M, fn):
    pickle.dump(M, open(fn, 'wb'))


def load_motor(fn):
    return pickle.load(open(fn, 'rb'))


if __name__ == '__main__':
    import lyrics as LY
    from scipy.io import wavfile
    text, midi, dur = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    out = sys.argv[4] if len(sys.argv) > 4 else 'voice.wav'
    nsyl = sum(len(LY.syllabify(LY.pron(t))) for t in LY._tokens(text))
    y, sr, art, M = sing(text, [(midi, dur)] * nsyl)
    y = np.nan_to_num(np.asarray(y, float)); y = y / (np.abs(y).max() + 1e-9) * 0.89
    wavfile.write(out, int(sr), (y * 32767).astype(np.int16)); print('wrote', out, '%.2f s' % (len(y) / sr))
