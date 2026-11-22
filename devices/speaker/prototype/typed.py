"""The product path, tracked (plan-2026-11-11 step 1c): the 8 fast phrases from TYPED text with the plan's own timing.

    python3 typed.py render [tag]     -> renders/ty_<phrase>_<tag>.wav / .json (default tag: typed)
    python3 typed.py table  [tag]     -> research/runs/<tag>/typed.json: the plan's phone durations vs the man's labels

What a user would give the device: the words (CMU dictionary pronunciation; a bracket override only where the dictionary's
vowel count differs from the sung line, as lyrics.parse allows) and one note per syllable. The notes are taken from the man
(his median pitch over each vowel, rounded to the nearest semitone; a syllable lasts from his vowel onset to the next one)
so that the melody is the song's and only the timing inside the syllables is ours: `score.timeline`, no human_bench
mapping (no REL_FRAC). The pitch goes through `score.pitch_command` and `score.ear` like the bench's (revision 5; both off
by default until step 3b closes). Tracked only (plan): nothing is fitted to this.
"""
import os, sys, json
import numpy as np
import human_bench as HB, bench

HERE = os.path.dirname(os.path.abspath(__file__))
# the words of bench.FAST (transcribed from the men's phone labels, 2026-11-11)
TEXT = {
    ('JLEE_sing_05', 1): "She's wondering what",
    ('VKOW_sing_05', 3): 'and brushes her long blonde hair',
    ('JLEE_sing_11', 7): 'I dreamed I held you in my arms',
    ('VKOW_sing_11', 3): 'when skies are gray',
    ('JTAN_sing_15', 6): 'is enough for this restless warrior just to be with you',
    ('JLEE_sing_15', 3): 'can be turned away',
    ('JTAN_sing_20', 5): "but it doesn't stop the pain",
    ('VKOW_sing_20', 7): 'how can we stay forever',
}


def notes_of(name, idx, n_syl):
    """one note per syllable from the man: his vowels in order (a diphthong is one vowel); if his vowel count differs from
    the text's syllables, the notes are spread over his vowels in proportion (declared: the line keeps his melody's shape)"""
    t0, t1, seg = HB.phrases(name)[idx]
    sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
    f = HB.pitch_track(x, sr, t0, t1, 100, hi=HB.f0_hi(name)); tq = t0 + np.arange(len(f)) / 100.0
    V = [(a, b) for a, b, p in seg if p in HB.VOWELS]
    on = [a for a, b in V] + [t1]
    pick = np.round(np.linspace(0, len(V) - 1, n_syl)).astype(int) if len(V) != n_syl else np.arange(n_syl)
    out = []
    for j, k in enumerate(pick):
        a, b = V[k]; m = (tq >= a) & (tq < b)
        hz = float(np.median(f[m])) if m.any() else float(np.median(f))
        nxt = on[pick[j + 1]] if j + 1 < len(pick) else t1
        out.append((int(round(69 + 12 * np.log2(hz / 440.0))), max(0.12, nxt - a)))
    return out, seg, len(V)


def render(tag='typed'):
    import lyrics as LY, score as SC, v2
    res = {}
    for (name, idx), text in TEXT.items():
        n_syl = None
        # count syllables with the dictionary (parse insists on one note per syllable: try counts until it accepts)
        for k in range(1, 30):
            try:
                LY.parse(text, [(60, 0.5)] * k); n_syl = k; break
            except Exception:
                continue
        notes, seg, nv = notes_of(name, idx, n_syl)
        sy = LY.parse(text, notes)
        art = SC.build(sy, v2.CPS)
        nf = len(art['lens']); cps = v2.CPS
        f0 = np.zeros(nf); t = 0.0; tt = np.arange(nf) / cps
        for m, d in art['notes']:
            f0[tt >= t] = 440.0 * 2 ** ((m - 69) / 12); t += d
        if SC.F0SHAPE:                                     # d38: the change placed / shaped as sung
            f0 = SC.note_f0(art['notes'], art['events'], nf, cps, art.get('_sylls'))
        N = int(nf / cps * v2.FS)
        hv = [(a, b) for k_, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
        areas = np.asarray(art['aopen'], float); Pl = SC.breath(f0, cps, N)
        go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f, Pl,
                                teeth=art['teeth'], holds=hv, releases=art.get('releases'))
        # plan revision 5: the score's notes through the body's pitch map (SPEAKER_PITCHMAP) and the singer's ear
        # (SPEAKER_EAR_N passes, listening over the notes' span); both off by default = the target itself, no pass
        cmd = SC.pitch_command(f0, areas, art['lens'], cps)
        (y, ug, ag), _ = SC.ear(go, cmd, f0, tt < t, cps, HB.f0_hi(name))
        fn = 'ty_%s_p%02d_%s' % (name, idx, tag); v2.save(y, fn)
        ev = [(str(k_), str(ph), float(a), float(b)) for k_, ph, a, b, p in art['events']]
        json.dump(dict(name=name, idx=idx, text=text, notes=notes, man_vowels=nv, syllables=n_syl, events=ev),
                  open(os.path.join(HB.REN, fn + '.json'), 'w'))
        res[fn] = dict(syllables=n_syl, man_vowels=nv)
        print('  %s: %d syllables (man %d vowels), %.1f s' % (fn, n_syl, nv, nf / cps), flush=True)
    return res


CLS = {**{p: 'stop' for p in 'bdgptk'}, **{p: 'fricative' for p in ('f', 'th', 's', 'sh', 'v', 'dh', 'z', 'zh', 'hh')},
       **{p: 'nasal' for p in ('m', 'n', 'ng')}, **{p: 'liquid/glide' for p in ('l', 'r', 'w', 'y')}}


def table(tag='typed'):
    """per consonant class: the plan's event durations vs the man's label durations of the same phones (matched in order
    by phone, difflib), and for stops the plan's closure vs the man's measured closure (REL_FRAC x label)"""
    import difflib
    rows = {}
    for (name, idx), text in TEXT.items():
        J = json.load(open(os.path.join(HB.REN, 'ty_%s_p%02d_%s.json' % (name, idx, tag))))
        seg = HB.phrases(name)[idx][2]
        man = [(p, b - a) for a, b, p in seg if p in CLS]
        ours = [(ph.lower(), b - a) for k, ph, a, b in J['events'] if ph.lower() in CLS]
        sm = difflib.SequenceMatcher(None, [p for p, _ in man], [p for p, _ in ours], autojunk=False)
        for blk in sm.get_matching_blocks():
            for q in range(blk.size):
                p, dm = man[blk.a + q]; _, do = ours[blk.b + q]
                if p in 'bdgptk': dm = dm * HB.REL_FRAC[p.upper()]          # the man's closure, not his whole label
                rows.setdefault(CLS[p], []).append((p, do, dm))
    out = {}
    for c, v in rows.items():
        r = np.array([do / dm for _, do, dm in v if dm > 0])
        out[c] = dict(n=len(v), ours_ms=float(1000 * np.median([do for _, do, _ in v])), man_ms=float(1000 * np.median([dm for _, _, dm in v])),
                      ratio_median=float(np.median(r)), ratio_p10=float(np.percentile(r, 10)), ratio_p90=float(np.percentile(r, 90)))
        print('  %-13s n %3d  ours %4.0f ms  man %4.0f ms  ours / man %.2f (p10 %.2f, p90 %.2f)' % (
            c, len(v), out[c]['ours_ms'], out[c]['man_ms'], out[c]['ratio_median'], out[c]['ratio_p10'], out[c]['ratio_p90']))
    d = os.path.join(HERE, '..', 'research', 'runs', tag); os.makedirs(d, exist_ok=True)
    json.dump(dict(about=__doc__.strip().split('\n')[0], classes=out), open(os.path.join(d, 'typed.json'), 'w'), indent=1)
    return out


if __name__ == '__main__':
    cmd = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else 'typed'
    if cmd == 'render': render(tag)
    elif cmd == 'table': table(tag)
