"""The articulation layer the singer ships with (slice 1, 2026-11-03): 'geo' = score.build (geometric articulators,
one gesture score), 'old' = articulate.build (Story 2005 area-function model), chosen by SPEAKER_ART (default geo).
The gate runs both: the old one makes the baseline, the shipping one is judged against it."""
import os

WHICH = os.environ.get('SPEAKER_ART', 'geo')


def build(sylls, cps, n_grid=None):
    if WHICH == 'old':
        import articulate as AR
        return AR.build(sylls, cps, n_grid)
    import score as SC
    return SC.build(sylls, cps, n_grid)


def vowel_shape(v, n):
    """(areas, length) of vowel v (articulate names: aa eh ii oo uu ...) on an n-section grid"""
    if WHICH == 'old':
        import articulate as AR
        return AR.vowel_area(v, n)
    import score as SC
    return SC.frame_areas(SC.targets()[v], n)


# vowel name -> a one-vowel lyric word (lyrics.parse accepts word[PHONES])
WORD = {'aa': 'ah[AA1]', 'ey': 'ay[EY1]', 'ii': 'ee[IY1]', 'oo': 'oh[OW1]', 'uu': 'oo[UW1]', 'eh': 'eh[EH1]'}


def sing_vowels(notes, P0=5.7):
    """sing [(midi, dur, vowel)] through the shipping articulation (no consonants)"""
    import singer as S, lyrics as LY
    art = build(LY.parse(' '.join(WORD[v] for m, d, v in notes), [(m, d) for m, d, v in notes]), S.CPS)
    return S.sing(None, P0=P0, art=art)
