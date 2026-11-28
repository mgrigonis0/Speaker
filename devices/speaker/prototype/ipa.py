"""d53 (stage 1 of the brain): IPA input. A word written as  word{IPA}  or  {IPA}  in the lyrics is sung from its IPA
transcription instead of the English dictionary: "Sveikas{ˈsʲvʲɛɪkɐs}", "{tau}".

The voice has targets (postures, timings) for the English phones only, so each IPA symbol maps to one of them:
- EXACT: the same sound (English's own phones and their usual IPA spellings).
- NEAR: a sound English lacks, sung as the closest one we have (a pure [e] as the diphthong EY, a trilled [r] as R,
  palatalization dropped). Only with SPEAKER_IPA_NEAR=1, and every substitution is reported (IPA.last_near); off, a NEAR
  symbol raises an error naming it. These are the sounds the brain's training must give their own targets.
- anything else raises an error: no silent guessing.
Stress: ˈ before a syllable marks primary (1), ˌ secondary (2), unmarked vowels 0; a word with no mark has its first
vowel stressed (1). Length ː, syllable dots, tie bars and the non-syllabic mark are read and dropped (the notes set the
length).   python3 ipa.py 'ˈsʲvʲɛɪkɐs'"""
import os, sys, unicodedata

EXACT = {
    # consonants
    'p': 'P', 'b': 'B', 't': 'T', 'd': 'D', 'k': 'K', 'ɡ': 'G', 'g': 'G', 'f': 'F', 'v': 'V', 'θ': 'TH', 'ð': 'DH',
    's': 'S', 'z': 'Z', 'ʃ': 'SH', 'ʒ': 'ZH', 'tʃ': 'CH', 'dʒ': 'JH', 'h': 'HH', 'm': 'M', 'n': 'N', 'ŋ': 'NG',
    'l': 'L', 'ɫ': 'L', 'ɹ': 'R', 'j': 'Y', 'w': 'W',
    # vowels (English's)
    'i': 'IY', 'ɪ': 'IH', 'eɪ': 'EY', 'ɛ': 'EH', 'æ': 'AE', 'ɑ': 'AA', 'ɔ': 'AO', 'oʊ': 'OW', 'əʊ': 'OW', 'ʊ': 'UH',
    'u': 'UW', 'ʌ': 'AH', 'ə': 'AH', 'ɜ': 'ER', 'ɝ': 'ER', 'ɚ': 'ER', 'aɪ': 'AY', 'aʊ': 'AW', 'ɔɪ': 'OY',
}
NEAR = {
    'e': 'EY', 'o': 'OW', 'a': 'AA', 'ɐ': 'AH', 'ɒ': 'AA', 'ɛɪ': 'EY', 'ɐɪ': 'AY', 'ɐʊ': 'AW', 'ɑɪ': 'AY', 'ɑʊ': 'AW',
    'ɔʊ': 'OW', 'oɪ': 'OY', 'ʉ': 'UW', 'ɨ': 'IH', 'y': 'UW', 'ʏ': 'UH', 'ø': 'ER', 'œ': 'ER',
    'r': 'R', 'ɾ': 'D', 'ʀ': 'R', 'ʁ': 'R', 'x': 'HH', 'ç': 'HH', 'χ': 'HH', 'ɲ': 'N', 'ʎ': 'L', 'ts': 'S', 'dz': 'Z',
    'ʋ': 'V', 'ʔ': '',
}
VOWELS = {'IY', 'IH', 'EY', 'EH', 'AE', 'AA', 'AO', 'OW', 'UH', 'UW', 'AH', 'ER', 'AY', 'AW', 'OY'}
DROP = {'ː', 'ˑ', '.', '͡', '‿', '̯', '-'}                      # length, syllable dots, tie bars, non-syllabic
MODS_NEAR = {'ʲ': 'palatalized', 'ʰ': 'aspirated', '̃': 'nasalized', 'ʷ': 'labialized', '̪': 'dental', '̥': 'devoiced',
             '̩': 'syllabic', 'ˠ': 'velarized'}
last_near = []


def to_arpa(s, near=None):
    """IPA string -> ARPAbet phones with stress digits on the vowels (as the CMU dictionary gives them)"""
    near = (os.environ.get('SPEAKER_IPA_NEAR', '0') == '1') if near is None else near
    s = unicodedata.normalize('NFC', s.strip().strip('/[]'))
    keys = sorted(set(EXACT) | set(NEAR), key=len, reverse=True)
    out = []; stress = None; marked = 'ˈ' in s or 'ˌ' in s; i = 0
    while i < len(s):
        c = s[i]
        if c in ('ˈ', 'ˌ'):
            stress = 1 if c == 'ˈ' else 2; i += 1; continue
        if c in DROP or c.isspace():
            i += 1; continue
        if c in MODS_NEAR:
            if not near:
                raise ValueError('IPA "%s": %s (%r) has no target yet (SPEAKER_IPA_NEAR=1 drops it)' % (s, MODS_NEAR[c], c))
            last_near.append('%s dropped' % MODS_NEAR[c]); i += 1; continue
        k = next((k for k in keys if s.startswith(k, i)), None)
        if k is None:
            raise ValueError('IPA "%s": no phone for %r (U+%04X)' % (s, c, ord(c)))
        if k in EXACT:
            p = EXACT[k]
        else:
            if not near:
                raise ValueError('IPA "%s": [%s] has no target of its own yet (nearest %s; SPEAKER_IPA_NEAR=1 allows it)'
                                 % (s, k, NEAR[k] or 'none'))
            p = NEAR[k]; last_near.append('[%s] as %s' % (k, p or 'nothing'))
        i += len(k)
        if not p: continue
        if p in VOWELS:
            st = stress if stress is not None else (0 if marked or any(q[-1].isdigit() for q in out) else 1)
            out.append(p + str(st)); stress = None
        else:
            out.append(p)
    if not any(q[-1].isdigit() for q in out):
        raise ValueError('IPA "%s": no vowel' % s)
    return out


if __name__ == '__main__':
    for a in sys.argv[1:]:
        del last_near[:]
        print(a, '->', ' '.join(to_arpa(a, near=True)), '| near:', '; '.join(last_near) or '-')
