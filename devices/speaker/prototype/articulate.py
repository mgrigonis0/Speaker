"""Stage B(a): articulation controller on Story's (2005) area-function model (story_vt).

Input: a phrase as syllables, each (midi, seconds, onset phones, nucleus phones, coda phones), ARPAbet-like phones.
Output, at the singer's control-chunk rate: tract areas on one phrase grid, velopharyngeal port area, an adduction
factor (for /h/), and per-note vowel areas (for the singer's pitch / loudness planning).

Rules (sources in research/notes/engine-architecture.md, Stage B):
- vowel substrate: q1, q2 (and larynx / lip length) per vowel from the fit to our MRI vowels (story_q.json),
  minimum-jerk transitions (Story 2005 eq. 14); vowel-to-vowel glides over VV_TRANS; diphthongs as two targets.
- consonants superimposed on the substrate (Ohman / Story tier II) with Story's Table I / II constrictions; each
  constriction's magnitude m_c rises over CV_TRANS (published CV transitions 25-48 ms), holds, and falls over CV_TRANS.
- nasals: port opens to Story's Table I a_np (1.04-1.26 cm^2) from shortly before the closure to after the
  release (Story: the port opens before the oral occlusion and closes after it).
- /h/: glottal abduction dip (adduction factor H_ADD) over the consonant; no oral constriction.
- voiced fricatives (DH, Z, V) and /h/ need the turbulence source (temporary Stage B addition, to come): until then
  they are their constrictions only.
- length tier: each frame keeps its own length (larynx height, lip protrusion): the areas are given on a fixed
  number of sections (the simulation grid) and the frame's length goes to the singer, which ramps the section
  lengths (Routine 1, 2026-11-02: one phrase length put /u/ F3 23 % and /I/ F3 11 % off).
- frames are built directly on the simulation grid: the vowel substrate (with the singer's lower tract) is
  resampled, the constriction factors are not interpolated: each grid cell keeps the smallest factor of the Story
  sections whose centres fall in it, so a one-section closure (/b m/ at the lips) stays closed (Routine 1: the
  resampling had left /m/ in "moon's" 0.09 cm^2 open and the fricative constrictions 2x too wide).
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
DUR = dict(stop=0.06, nasal=0.07, fric=0.08, liquid=0.07, h=0.08, glide=0.07)   # s, consonant hold (sung, short)
LARYNX_DROP = 0.8     # cm: vt_model.singer's default larynx lowering (the singer's lower tract, Mainka 2015)
TAIL = 0.25           # s: the last note is held this long after its coda (singer.RELEASE: the voice fades on it)

Q = json.load(open(os.path.join(HERE, 'story_q.json')))      # vowel -> [q1, q2, pg, pm]
VOWEL = {'AA': 'aa', 'AH': 'ah', 'UW': 'uu', 'EY': 'ey', 'IH': 'ih', 'IY': 'ii', 'EH': 'eh', 'AE': 'ae', 'AO': 'aw',
         'OW': 'oo', 'UH': 'uh'}
DIPH = {'AY': ('aa', 'ih'), 'OY': ('aw', 'ih'), 'AW': ('aa', 'uh')}
CONS = {'B': ('stop', 'b'), 'D': ('stop', 'd'), 'G': ('stop', 'g'), 'P': ('stop', 'b'), 'T': ('stop', 'd'), 'K': ('stop', 'g'),
        'M': ('nasal', 'm'), 'N': ('nasal', 'n'), 'NG': ('nasal', 'ng'),
        'F': ('fric', 'f'), 'V': ('fric', 'f'), 'TH': ('fric', 'th'), 'DH': ('fric', 'th'), 'S': ('fric', 's'), 'Z': ('fric', 's'),
        'SH': ('fric', 'sh'), 'ZH': ('fric', 'sh'), 'R': ('liquid', 'r'), 'L': ('liquid', 'l'), 'HH': ('h', None),
        'W': ('glide', 'w'), 'Y': ('glide', 'j')}
# affricates as a stop closure followed by its fricative (alveolar closure, postalveolar release)
VOICELESS = {'P', 'T', 'K', 'F', 'TH', 'S', 'SH', 'HH'}
AFFRIC = {'CH': ['T', 'SH'], 'JH': ['D', 'ZH']}
# glides (Stage B): /w/, /j/ are "extreme /u/, /i/" (Espy-Wilson 1992): the substrate moves to the vowel and a
# tighter constriction is added at its narrowest place (lips for /u/, palate for /i/). a_c 0.07 cm^2 (r_c 6): /w/ F1
# 271 / F2 663 Hz (our /u/ 303 / 677: both lower, as published; indicative synthesis targets 250 / 750); /j/ F1 262 /
# F3 3087 (our /i/ 307 / 2828: F1 lower, F3 higher, as published). `sb_glide_check.py`
GLIDE = {'w': ('uu', (44, 0.07, 6, 1.0, 1.0)), 'j': ('ii', (32, 0.07, 6, 1.0, 1.0))}


def _mj(t, t0, t1):
    return SV.minjerk((t - t0) / max(t1 - t0, 1e-9))


def timeline(sylls):
    """-> notes [(midi, dur, vowel)], vowel targets [(t, vowel)], consonant events [(kind, name, t_on, t_off)]"""
    t = 0.0; notes = []; vt = []; ev = []
    ex = lambda ph: [q for p in ph for q in AFFRIC.get(p, [p])]
    sylls = [(m, d, ex(o), n, ex(c)) for m, d, o, n, c in sylls]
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


def grid_n(L):
    """tract sections of the simulation grid for a phrase of mean length L (as phys_tract.resample_area)"""
    return max(2, int(round(L / 0.4)))


# Singer's lower tract (2026-11-02 recalibration to VocalSet singers, sv_fit.py): shared by all vowels.
# drop: larynx lowering (cm) and widen: hypopharynx widening (fraction), as vt_model.singer (Mainka et al. 2015);
# epi_area / epi_len: an epilarynx tube (glottis to epi_len cm, area epi_area cm^2) kept on every vowel, blended into
# the vowel's own shape over the next 0.4 cm. Our speaker's MRI vowels have such a tube only in /a/ (~0.2-0.33 cm^2
# up to ~3 cm); in /i o u/ it opens after ~1.2 cm. Trained singers keep it narrow on all vowels (the singer's formant,
# Sundberg 1974; Titze & Story 1997). epi_len 2.8 cm = our speaker's /a/ tube.
# Fitted (sv_fit.py, renders/sv_fit.json): grid over epi_area 0.2-0.5, drop 0.8-1.6, widen 0.219-0.45; best 0.5 / 1.2 /
# 0.45 (0.5 / 0.8 / 0.45 within 0.4 %; epi_area at the top of its range: noted). Cardinal vowels within 3.5 % of the
# singers' F1-F4 except /u/ F2 -9 % (low weight: the singers' spread is too wide to trust).
LOWER = dict(drop=1.2, widen=0.45, epi_area=0.5, epi_len=2.8, epi_tube=True)


def _singer_x(x):
    """vt_model.singer's coordinate map (larynx lowered by stretching the hypopharynx), x in cm from the glottis"""
    drop = LOWER['drop']; e, h = V.EPI_TOP, V.HYPO_TOP
    return np.where(x < e, x, np.where(x < h, e + (x - e) * (1 + drop / (h - e)), x + drop))


def frame(q1, q2, pg, pm, cons, n):
    """one frame on n equal sections: (areas, length cm). Substrate: Story tier I + III, singer's lower tract;
    constrictions: Story tier II factors, min-preserving per cell (see module notes)"""
    Vv = SV.vowel(q1, q2); Ls = SV.lengths(pg=pg, pm=pm)
    Au, tot = SV.to_uniform(Vv, Ls)
    if LOWER['epi_tube']:
        xu = (np.arange(len(Au)) + 0.5) * tot / len(Au); le = LOWER['epi_len']
        w = np.clip((xu - le) / 0.4, 0.0, 1.0); w = w * w * (3 - 2 * w)
        Au = LOWER['epi_area'] * (1 - w) + Au * w
    A2, L2 = V.singer(Au, larynx_drop=LOWER['drop'], hypo_widen=LOWER['widen'], dx=tot / len(Au))   # Mainka 2015
    x0 = (np.arange(len(A2)) + 0.5) / len(A2); x1 = (np.arange(n) + 0.5) / n
    sub = np.interp(x1, x0, A2)
    if not cons:
        return sub, L2
    Cf = np.ones(SV.N)
    for c in cons:
        Cf = Cf * SV.constriction(Vv, *c)
    edges = np.concatenate([[0.0], np.cumsum(Ls)]); xc = 0.5 * (edges[:-1] + edges[1:])
    rc = _singer_x(xc) / L2                                     # Story section centres, relative, on the sung tract
    Cg = np.interp(x1, rc, Cf)
    cell = np.minimum((rc * n).astype(int), n - 1)
    np.minimum.at(Cg, cell, Cf)
    return sub * Cg, L2


def vowel_area(v, n=44):
    q1, q2, pg, pm = Q[v]
    return frame(q1, q2, pg, pm, [], n)


def build(sylls, cps, n_grid=None):
    """returns dict: notes (for singer.sing), note_areas + note_lens, L (mean length), n_grid, areas (nchunk x n_grid),
    lens (nchunk, cm: each frame's own length), vp (nchunk), addu (nchunk), events, n_chunks"""
    notes, vt, ev, T = timeline(sylls)
    nchunk = int(T * cps); tt = np.arange(nchunk) / cps
    # vowel substrate parameters over time: minimum-jerk from each target to the next, VV_TRANS wide, centred on
    # the target time (the first target holds from 0)
    P = np.array([Q[v] for _, v in vt]); tv = np.array([t for t, _ in vt])
    par = np.empty((nchunk, 4)); par[:] = P[0]
    sj = np.ones((nchunk, len(vt) + 1)); sj[:, len(vt)] = 0.0
    for j in range(1, len(vt)):
        s = _mj(tt, tv[j] - 0.5 * VV_TRANS, tv[j] + 0.5 * VV_TRANS); sj[:, j] = s
        par = par + (P[j] - P[j - 1])[None, :] * s[:, None]
    # weight of each vowel target in the substrate at each chunk (the same minimum-jerk blend as the shape), for the
    # singer's pitch feed-forward over the articulated vowels
    vw = np.clip(sj[:, :-1] - sj[:, 1:], 0.0, 1.0)
    mags = []; son = []
    vp = np.zeros(nchunk); addu = np.ones(nchunk)
    for k, nm, t_on, t_off, ph in ev:
        if ph in VOICELESS:
            # voiceless obstruents: a glottal opening gesture over the consonant, as for /h/ (Loefqvist & Yoshioka
            # 1980: one abduction peak per voiceless obstruent, near its middle for fricatives)
            mid = 0.5 * (t_on + t_off); w = np.clip(1 - np.abs(tt - mid) / (0.5 * (t_off - t_on) + CV_TRANS), 0, 1)
            addu = np.minimum(addu, 1 - (1 - H_ADD) * SV.minjerk(w))
        if k == 'h':
            mid = 0.5 * (t_on + t_off); w = np.clip(1 - np.abs(tt - mid) / (0.5 * (t_off - t_on) + CV_TRANS), 0, 1)
            addu = np.minimum(addu, 1 - (1 - H_ADD) * SV.minjerk(w)); continue
        rise = _mj(tt, t_on - CV_TRANS, t_on)
        # the phrase-final coda is held to the end (the voice fades on it, no release)
        fall = 1 - _mj(tt, t_off, t_off + CV_TRANS) if t_off < T - TAIL - 1e-6 else np.ones_like(tt)
        env = np.minimum(rise, fall)
        if k in ('nasal', 'liquid', 'glide'):
            son.append((ph, k, env.copy()))           # voiced sonorants carry the sung pitch: the singer plans them
        if k == 'glide':
            gv, gc = GLIDE[nm]
            par = par + (np.array(Q[gv])[None, :] - par) * env[:, None]
            mags.append((gc[:4], gc[4] * env))
            continue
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
    # frames: the grid size is fixed by the phrase's mean length (lengths only, cheap), then every frame is built on it
    lens = np.array([float(SV.lengths(pg=par[i, 2], pm=par[i, 3]).sum()) + LOWER['drop'] for i in range(nchunk)])
    L = float(np.mean(lens)); n = n_grid or grid_n(L)
    areas = np.empty((nchunk, n))
    for i in range(nchunk):
        cons = [(c[0], c[1], c[2], c[3], m[i]) for c, m in mags if m[i] > 1e-4]
        areas[i], lens[i] = frame(par[i, 0], par[i, 1], par[i, 2], par[i, 3], cons, n)
    note_areas = []; note_lens = []
    for midi, d, v in notes:
        A2, L2 = vowel_area(v, n); note_areas.append(A2); note_lens.append(L2)
    return dict(notes=[(m, d) for m, d, v in notes], note_vowels=[v for m, d, v in notes], note_areas=note_areas,
                note_lens=note_lens, L=L, n_grid=n, areas=areas, lens=lens, vp=vp, addu=addu, free=free, events=ev,
                n_chunks=nchunk, vowel_targets=vt, vw=vw,
                sonorants=[(ph, k, e, int(np.argmax(e))) for ph, k, e in son],
                vowel_shapes={v: vowel_area(v, n) for v in set(v for _, v in vt)})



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
