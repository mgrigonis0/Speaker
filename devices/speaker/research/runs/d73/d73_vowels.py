"""d73: brain or body for the vowels the user heard wrong ("meaowsic": the oo of music; "pur-teh": the ee of party).

Three readings per vowel, each in the same units (F1-F3, Hz):
  target  - the vowel's posture in the planner's table (score.targets()), through the body's physics as a still tube
            (v2.impulse: the transfer function, no measurement error)
  command - the tube the planner (the brain) actually commands, frame by frame through the vowel, the same way
  sound   - the rendered sound itself, Burg LPC on its middle (Praat via parselmouth: research only, never shipped)
and the men's sung vowel the targets were fitted to (d40: NUS men x 0.911, our body's size).
Brain: the command misses the target (timing, coarticulation, a context rule). Body: the target / command is right
but its sound is not (the physics), or the target itself is wrong (the posture table).
    python3 d73_vowels.py            (from devices/speaker/prototype's parent: research/runs/d73)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); os.chdir(PROTO)
import numpy as np
import cfg, v2, voice, lyrics as LY, score as SC

WANT = {'uu': (343, 1129, 2142), 'ii': (334, 1961, 2393)}     # renders/g_vowels_d40.json 'want'


def tube_F(a, L):
    pk = [f for f, bw in v2.peaks_bw(v2.impulse(np.asarray(a, float), float(L)), 3500)]
    return (pk + [np.nan] * 3)[:3]


def sound_F(y, sr, t0, t1):
    import parselmouth
    s = parselmouth.Sound(np.asarray(y, float), sr)
    fm = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    ts = np.linspace(t0, t1, 25)
    F = np.array([[fm.get_value_at_time(k, t) for k in (1, 2, 3)] for t in ts])
    return np.nanmedian(F, 0)


def line(text, notes, vowel, nth=0):
    """the vowel's nth occurrence: target, command (median over its middle half, and the closest frame to the target),
    sound (middle half). Settings come from the environment (each case runs in its own process)."""
    art = SC.build(LY.parse(text, notes), v2.CPS)
    vt = art['vowel_targets']; occ = [i for i, (t, v) in enumerate(vt) if v == vowel]
    i = occ[nth]; t0 = vt[i][0]
    later = [a for k_, ph, a, b, p in art['events'] if a > t0 + 1e-6] + [t for t, v in vt if t > t0 + 1e-6] + [sum(d for m, d in art['notes'])]
    t1 = min(later)
    cps = v2.CPS; fr = np.arange(int(t0 * cps), int(t1 * cps))
    A = np.asarray(art['aopen'], float); Ls = np.asarray(art['lens'], float)
    cmd = np.array([tube_F(A[f], Ls[f]) for f in fr])
    tgt = tube_F(*SC.frame_areas(SC.targets()[vowel], A.shape[1]))
    want = np.array(WANT[vowel], float)
    best = cmd[np.argmin(np.nansum((np.log(cmd / want)) ** 2, 1))]
    mid = cmd[len(cmd) // 4: max(len(cmd) // 4 + 1, 3 * len(cmd) // 4)]
    y, sr, art2, M = voice.sing(text, notes)
    q = 0.25 * (t1 - t0)
    snd = sound_F(y, sr, t0 + q, t1 - q)
    return dict(text=text, vowel=vowel, t=(round(t0, 3), round(t1, 3)), want=want.tolist(), target=np.round(tgt).tolist(),
                command_mid=np.round(np.nanmedian(mid, 0)).tolist(), command_closest=np.round(best).tolist(),
                sound=np.round(snd).tolist(), y=y, sr=sr)


if __name__ == '__main__':
    from scipy.io import wavfile
    out = os.path.join(HERE, 'wav'); os.makedirs(out, exist_ok=True)
    cases = [
        ('uu held', "who", [(50, 2.0)], 'uu', 0, None),
        ('uu in music', "music", [(50, 0.4), (52, 0.4)], 'uu', 0, None),
        ('uu in music, slow', "music", [(50, 1.2), (52, 0.6)], 'uu', 0, None),
        ('uu in you', "you", [(50, 0.6)], 'uu', 0, None),
        ('ii held', "he", [(50, 2.0)], 'ii', 0, None),
        ('ii in party (tongue hard)', "party", [(50, 0.4), (55, 0.6)], 'ii', 0, None),
        ('ii in party (tongue middle)', "party", [(50, 0.4), (55, 0.6)], 'ii', 0, {'SPEAKER_CBODY': 0}),
        ('ii in party (tongue soft)', "party", [(50, 0.4), (55, 0.6)], 'ii', 0, {'SPEAKER_CBODY': 1}),
        ('ii in party (no flap)', "party", [(50, 0.4), (55, 0.6)], 'ii', 0, {'SPEAKER_FLAP': 0}),
        ('ii in sweet', "sweet", [(50, 0.6)], 'ii', 0, None),
        # the device's knobs (the user's takes were sung with the device: which knob makes oo / ee open?)
        ('uu in music, jaw 0.5', "music", [(50, 0.4), (52, 0.4)], 'uu', 0, {'SPEAKER_SINGJAW': 0.5}),
        ('uu in music, jaw 1.0', "music", [(50, 0.4), (52, 0.4)], 'uu', 0, {'SPEAKER_SINGJAW': 1.0}),
        ('ii in party, jaw 0.5', "party", [(50, 0.4), (55, 0.6)], 'ii', 0, {'SPEAKER_SINGJAW': 0.5}),
        ('ii in party, jaw 1.0', "party", [(50, 0.4), (55, 0.6)], 'ii', 0, {'SPEAKER_SINGJAW': 1.0}),
        ('uu in music, voice -0.5', "music", [(50, 0.4), (52, 0.4)], 'uu', 0, {'V2_VOICE': -0.5}),
        ('uu in music, voice +0.5', "music", [(50, 0.4), (52, 0.4)], 'uu', 0, {'V2_VOICE': 0.5}),
        ('ii in party, voice +0.5', "party", [(50, 0.4), (55, 0.6)], 'ii', 0, {'V2_VOICE': 0.5}),
        ('uu in music, larynx 0', "music", [(50, 0.4), (52, 0.4)], 'uu', 0, {'V2_LARYNX': 0.0}),
        ('uu in music, breath 12', "music", [(50, 0.4), (52, 0.4)], 'uu', 0, {'SPEAKER_BREATH_P': 12}),
        ('ii in party, breathy', "party", [(50, 0.4), (55, 0.6)], 'ii', 0, {'V2_AADD': 0.12}),
    ]
    if len(sys.argv) > 1:                   # one case, in this process (its settings already in the environment)
        name, text, notes, v, nth, env = cases[int(sys.argv[1])]
        r = line(text, notes, v, nth)
        wavfile.write(os.path.join(out, name.replace(' ', '_').replace('(', '').replace(')', '').replace(',', '') + '.wav'), r['sr'],
                      (np.clip(r['y'] / max(1e-9, np.abs(r['y']).max()) * 0.89, -1, 1) * 32767).astype(np.int16))
        r.pop('y'); r.pop('sr'); r['case'] = name
        json.dump(r, open(os.path.join(out, 'case%d.json' % int(sys.argv[1])), 'w'))
        sys.exit(0)
    import subprocess
    res = []
    only = [int(a) for a in os.environ.get('D73_CASES', '').split(',') if a]
    for i, (name, text, notes, v, nth, env) in enumerate(cases):
        if only and i not in only: continue
        e = dict(os.environ, **{k: str(x) for k, x in (env or {}).items()})
        subprocess.run([sys.executable, os.path.abspath(__file__), str(i)], env=e, check=True, capture_output=True)
        r = json.load(open(os.path.join(out, 'case%d.json' % i)))
        res.append(r)
        print("%-28s want %-18s target %-22s command mid %-22s closest %-22s sound %s" % (
            name, r['want'], r['target'], r['command_mid'], r['command_closest'], r['sound']), flush=True)
    json.dump(res, open(os.path.join(HERE, 'd73_vowels.json'), 'w'), indent=1)
