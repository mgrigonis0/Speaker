"""Stage B: lyric text -> syllables for articulate.build (text -> phonemes).

parse(text, notes) -> [(midi, seconds, onset, nucleus, coda), ...], one syllable per note.
- Pronunciation: CMU Pronouncing Dictionary (`cmudict` package, ARPAbet with stress digits; first variant), or a
  per-word override in brackets: "ho-ri-zon[HH AH1 R AY1 Z AH0 N]" (sung diction often differs from the dictionary's
  reduced forms). Unknown words raise an error asking for an override (no guessed letter-to-sound).
- Syllables: one per vowel; consonants between vowels split by the maximal-onset principle with English legal onsets
  (Kahn 1976; Selkirk 1982: the longest legal onset goes to the following syllable). Sung practice moves a word-final
  consonant onto a following vowel-initial word only inside a word, not across words (no liaison by default).
- Hyphens in the text are only for reading ("ga-zing"); the dictionary's vowel count decides the syllables, and the
  total must equal the number of notes.
Usage: python3 lyrics.py   (prints the test phrase)"""
import re

VOWELS = {'AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'}
_ST = {'P', 'T', 'K'}
# legal English onsets (two and three consonants); any single consonant except NG is legal
ONSETS2 = ({('S', c) for c in ('P', 'T', 'K', 'M', 'N', 'L', 'W', 'F')} |
           {(c, 'R') for c in ('P', 'B', 'T', 'D', 'K', 'G', 'F', 'TH', 'SH')} |
           {(c, 'L') for c in ('P', 'B', 'K', 'G', 'F', 'S')} |
           {(c, 'W') for c in ('T', 'D', 'K', 'G', 'TH', 'S')} |
           {(c, 'Y') for c in ('P', 'B', 'F', 'V', 'K', 'G', 'M', 'HH', 'N')})
ONSETS3 = {('S', 'P', 'R'), ('S', 'T', 'R'), ('S', 'K', 'R'), ('S', 'P', 'L'), ('S', 'K', 'W'), ('S', 'K', 'Y'),
           ('S', 'P', 'Y')}

_dict = None


def _cmu():
    global _dict
    if _dict is None:
        import cmudict
        _dict = cmudict.dict()
    return _dict


def _legal(c):
    if len(c) == 0:
        return True
    if len(c) == 1:
        return c[0] != 'NG'
    if len(c) == 2:
        return tuple(c) in ONSETS2
    if len(c) == 3:
        return tuple(c) in ONSETS3
    return False


def pron(word):
    """ARPAbet phones (stress digits removed) of one word token, with optional [override]"""
    m = re.match(r"^(.*?)\[(.+)\]$", word)
    if m:
        return [re.sub(r'\d', '', p) for p in m.group(2).split()]
    w = re.sub(r"[^a-z']", '', word.lower().replace('-', ''))
    d = _cmu()
    for key in (w, w.strip("'"), w.replace("'", '')):
        if key in d:
            return [re.sub(r'\d', '', p) for p in d[key][0]]
    raise KeyError(f'"{word}" is not in the CMU dictionary: give its pronunciation, e.g. {w}[HH AH0 L OW1]')


def syllabify(ph):
    """phones of one word -> [(onset, nucleus, coda)] by maximal onset"""
    vi = [i for i, p in enumerate(ph) if p in VOWELS]
    if not vi:
        raise ValueError(f'no vowel in {ph}')
    sy = []
    start = 0
    for k, v in enumerate(vi):
        if k + 1 < len(vi):
            cl = ph[v + 1:vi[k + 1]]
            j = 0                                  # the longest legal onset goes to the next syllable
            while not _legal(cl[j:]):
                j += 1
            coda = cl[:j]; nxt = v + 1 + j
        else:
            coda = ph[v + 1:]; nxt = len(ph)
        sy.append((ph[start:v], [ph[v]], coda)); start = nxt
    return sy


def parse(text, notes):
    """text: words separated by spaces (punctuation ignored); notes: [(midi, seconds)] one per syllable"""
    toks = re.findall(r"[^\s\[]+\[[^\]]*\]|[^\s]+", re.sub(r'[,.;:!?"]', ' ', text))
    syl = []
    for t in toks:
        syl += syllabify(pron(t))
    if len(syl) != len(notes):
        raise ValueError(f'{len(syl)} syllables but {len(notes)} notes: '
                         + ' | '.join(' '.join(o + n + c) for o, n, c in syl))
    return [(m, d, list(o), list(n), list(c)) for (m, d), (o, n, c) in zip(notes, syl)]


TEST_TEXT = "Ah, the moon's ga-zing o-ver the ho-ri-zon[HH AH1 R AY1 Z AH0 N]"
TEST_NOTES = [(49, 0.55), (52, 0.40), (56, 0.55), (56, 0.40), (54, 0.45), (52, 0.40), (51, 0.45), (52, 0.40),
              (54, 0.45), (52, 0.45), (49, 1.40)]

if __name__ == '__main__':
    for s in parse(TEST_TEXT, TEST_NOTES):
        print(s)
