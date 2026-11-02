"""Stage B(a): articulation controller on Story's (2005) area-function model (story_vt).

Input: a phrase as syllables, each (midi, seconds, onset phones, nucleus phones, coda phones), ARPAbet-like phones.
Output, at the singer's control-chunk rate: tract areas on one phrase grid, velopharyngeal port area, an adduction
factor (for /h/), and per-note vowel areas (for the singer's pitch / loudness planning).

Rules (sources in research/engine-architecture.md, Stage B):
- vowel substrate: q1, q2 (and larynx / lip length) per vowel from the fit to our MRI vowels (story_q.json),
  minimum-jerk transitions (Story 2005 eq. 14); vowel-to-vowel glides over VV_TRANS; diphthongs as two targets.
- consonants superimposed on the substrate (Ohman / Story tier II) with Story's Table I / II constrictions; each
  constriction's magnitude m_c rises over CV_TRANS (published CV transitions 25-48 ms), holds, and falls over CV_TRANS.
- nasals: port opens to Story's Table I a_np (1.04-1.26 cm^2) from shortly before the closure to after the
  release (Story: the port opens before the oral occlusion and closes after it).
- /h/: glottal abduction dip (adduction factor H_ADD) over the consonant; no oral constriction.
- voiced fricatives (DH, Z, V) and /h/ need the turbulence source (temporary Stage B addition, to come): until then
  they are their constrictions only.
- length tier: each frame's own length is mapped onto the fixed phrase grid by relative position (the network
  keeps one grid per phrase); lip protrusion / larynx changes therefore act through shape, not length (declared
  simplification).
"""
import json, os
import numpy as np
import story_vt as SV
import vt_model as V

HERE = os.path.dirname(os.path.abspath(__file__))
CV_TRANS = 0.035      # s, constriction onset / release (published CV transitions 25-48 ms)
VV_TRANS = 0.12       # s, vowel-to-vowel glide (singer.VOWEL_TRANS)
VP_NASAL = None       # port area of a nasal: Story's Table I a_np per nasal (1.04 / 1.09 / 1.26 cm^2). The VCV demo's
                      # 0.1 cm^2 choked running voicing: ~250 cm^3/s through 0.1 cm^2 needs ~5 cmH2O, so oral pressure
                      # rose to subglottal, voicing collapsed in /m/ and the releases burst like stops
VP_LEAD = 0.04        # s: port opens this much before the oral closure, closes this much after the release
H_ADD = 0.35          # adduction factor at the middle of /h/
DUR = dict(stop=0.06, nasal=0.07, fric=0.08, liquid=0.07, h=0.08)   # s, consonant hold (sung, short)
TAIL = 0.25           # s: the last note is held this long after its coda (singer.RELEASE: the voice fades on it)

Q = json.load(open(os.path.join(HERE, 'story_q.json')))      # vowel -> [q1, q2, pg, pm]
VOWEL = {'AA': 'aa', 'AH': 'ah', 'UW': 'uu', 'EY': 'ey', 'IH': 'ih', 'IY': 'ii', 'EH': 'eh', 'AE': 'ae', 'AO': 'aw',
         'OW': 'oo', 'UH': 'uh'}
DIPH = {'AY': ('aa', 'ih'), 'OY': ('aw', 'ih'), 'AW': ('aa', 'uh')}
CONS = {'B': ('stop', 'b'), 'D': ('stop', 'd'), 'G': ('stop', 'g'), 'P': ('stop', 'b'), 'T': ('stop', 'd'), 'K': ('stop', 'g'),
        'M': ('nasal', 'm'), 'N': ('nasal', 'n'), 'NG': ('nasal', 'ng'),
        'F': ('fric', 'f'), 'V': ('fric', 'f'), 'TH': ('fric', 'th'), 'DH': ('fric', 'th'), 'S': ('fric', 's'), 'Z': ('fric', 's'),
        'SH': ('fric', 'sh'), 'ZH': ('fric', 'sh'), 'R': ('liquid', 'r'), 'L': ('liquid', 'l'), 'HH': ('h', None)}


def _mj(t, t0, t1):
    return SV.minjerk((t - t0) / max(t1 - t0, 1e-9))


def timeline(sylls):
    """-> notes [(midi, dur, vowel)], vowel targets [(t, vowel)], consonant events [(kind, name, t_on, t_off)]"""
    t = 0.0; notes = []; vt = []; ev = []
    for k_, (midi, d, onset, nucleus, coda) in enumerate(sylls):
        # sung practice: onset consonants come before the beat so the vowel lands on it (the first syllable,
        # with nothing before it, starts its consonants at 0)
        on_d = sum(DUR[CONS[ph][0]] for ph in onset)
        tc = t - on_d if k_ else t
        for ph in onset:
            k, nm = CONS[ph]; dd = DUR[k]; ev.append((k, nm, tc, tc + dd, ph)); tc += dd
        t_end = t + d
        nxt = sylls[k_ + 1][2] if k_ + 1 < len(sylls) else []          # the next onset takes the end of this note
        coda_d = sum(DUR[CONS[ph][0]] for ph in coda) + sum(DUR[CONS[ph][0]] for ph in nxt)
        vs = []
        for ph in nucleus:
            if ph in DIPH: vs += list(DIPH[ph])
            elif ph == 'ER': vs.append('ah'); ev.append(('liquid', 'r', tc + 0.3 * (t_end - coda_d - tc), t_end - coda_d, 'R'))
            else: vs.append(VOWEL[ph])
        tc = max(tc, t)
        span = (t_end - coda_d) - tc
        for j, v in enumerate(vs):
            vt.append((tc + span * (j / len(vs)) if j else tc, v))
        tcc = t_end - coda_d
        for ph in coda:
            k, nm = CONS[ph]; dd = DUR[k]; ev.append((k, nm, tcc, tcc + dd, ph)); tcc += dd
        notes.append((midi, d, vs[0]))
        t = t_end
    m_, d_, v_ = notes[-1]; notes[-1] = (m_, d_ + TAIL, v_)
    return notes, vt, ev, t + TAIL


def frame(q1, q2, pg, pm, cons):
    A, L = SV.area_function(q1, q2, cons=cons, pg=pg, pm=pm)
    Au, tot = SV.to_uniform(A, L)
    return Au, tot


def vowel_area(v):
    q1, q2, pg, pm = Q[v]
    Au, tot = frame(q1, q2, pg, pm, [])
    return V.singer(Au, dx=tot / len(Au))                       # the singer's lower tract (Mainka 2015)


def build(sylls, cps, n_grid=44):
    """returns dict: notes (for singer.sing), note_areas, L (phrase grid length), areas (nchunk x n_grid), vp (nchunk),
    addu (nchunk), events, n_chunks"""
    notes, vt, ev, T = timeline(sylls)
    nchunk = int(T * cps); tt = np.arange(nchunk) / cps
    # vowel substrate parameters over time: minimum-jerk from each target to the next, VV_TRANS wide, centred on
    # the target time (the first target holds from 0)
    P = np.array([Q[v] for _, v in vt]); tv = np.array([t for t, _ in vt])
    par = np.empty((nchunk, 4)); par[:] = P[0]
    for j in range(1, len(vt)):
        s = _mj(tt, tv[j] - 0.5 * VV_TRANS, tv[j] + 0.5 * VV_TRANS)
        par = par + (P[j] - P[j - 1])[None, :] * s[:, None]
    mags = []
    vp = np.zeros(nchunk); addu = np.ones(nchunk)
    for k, nm, t_on, t_off, ph in ev:
        if k == 'h':
            mid = 0.5 * (t_on + t_off); w = np.clip(1 - np.abs(tt - mid) / (0.5 * (t_off - t_on) + CV_TRANS), 0, 1)
            addu = np.minimum(addu, 1 - (1 - H_ADD) * SV.minjerk(w)); continue
        rise = _mj(tt, t_on - CV_TRANS, t_on)
        # the phrase-final coda is held to the end (the voice fades on it, no release)
        fall = 1 - _mj(tt, t_off, t_off + CV_TRANS) if t_off < T - TAIL - 1e-6 else np.ones_like(tt)
        env = np.minimum(rise, fall)
        if k == 'liquid':
            q1_, q2_, lcs, acs, rcs, scs, mcs = SV.LIQ_TUNED[nm]
            for c in zip(lcs, acs, rcs, scs, mcs):
                mags.append((c[:4], c[4] * env))
        else:
            q1_, q2_, lc, ac, rc, sc, mc, anp = SV.CONS[nm]
            mags.append(((lc, ac, rc, sc), mc * env))
            if k == 'nasal':
                pr = _mj(tt, t_on - VP_LEAD - CV_TRANS, t_on - VP_LEAD)
                pf = 1 - _mj(tt, t_off + VP_LEAD, t_off + VP_LEAD + CV_TRANS) if t_off < T - TAIL - 1e-6 else np.ones_like(tt)
                vp = np.maximum(vp, anp * np.minimum(pr, pf))
    # chunks free of consonants (the singer's loudness ear integrates only there: a consonant is meant to be
    # quieter, and integrating its dip pushed the breath pressure up 5-9 dB and the pitch up to 130 cents sharp)
    busy = np.zeros(nchunk)
    for c, m in mags: busy = np.maximum(busy, m / max(np.max(m), 1e-9))
    free = (busy < 0.02) & (vp < 0.01) & (addu > 0.99)
    # frames
    raw = []; lens = []
    for i in range(nchunk):
        cons = [(c[0], c[1], c[2], c[3], m[i]) for c, m in mags if m[i] > 1e-4]
        Au, tot = frame(par[i, 0], par[i, 1], par[i, 2], par[i, 3], cons)
        A2, L2 = V.singer(Au, dx=tot / len(Au))
        raw.append(A2); lens.append(L2)
    L = float(np.mean(lens))
    areas = np.array([np.interp((np.arange(n_grid) + 0.5) / n_grid, (np.arange(len(a)) + 0.5) / len(a), a) for a in raw])
    note_areas = []
    for midi, d, v in notes:
        A2, L2 = vowel_area(v)
        note_areas.append(np.interp((np.arange(n_grid) + 0.5) / n_grid, (np.arange(len(A2)) + 0.5) / len(A2), A2))
    return dict(notes=[(m, d) for m, d, v in notes], note_vowels=[v for m, d, v in notes], note_areas=note_areas, L=L,
                areas=areas, vp=vp, addu=addu, free=free, events=ev, n_chunks=nchunk, vowel_targets=vt)


# the user's test phrase (Stage B listening check): "Ah, the moon's gazing over the horizon", C# minor
LYRIC = [(49, 0.55, [], ['AA'], []),              # Ah      C#3
         (52, 0.40, ['DH'], ['AH'], []),          # the     E3
         (56, 0.55, ['M'], ['UW'], ['N', 'Z']),   # moon's  G#3
         (56, 0.40, ['G'], ['EY'], []),           # ga-     G#3
         (54, 0.45, ['Z'], ['IH'], ['NG']),       # -zing   F#3
         (52, 0.40, [], ['OW'], []),              # o-      E3
         (51, 0.45, ['V'], ['ER'], []),           # -ver    D#3
         (52, 0.40, ['DH'], ['AH'], []),          # the     E3
         (54, 0.45, ['HH'], ['AH'], []),          # ho-     F#3
         (52, 0.45, ['R'], ['AY'], []),           # -ri-    E3
         (49, 1.40, ['Z'], ['AH'], ['N'])]        # -zon    C#3 (held)
