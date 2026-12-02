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
import os, re

VOWELS = {'AA', 'AE', 'AH', 'AX', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'}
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


# d53: tokens: word[ARPABET], word{IPA} / {IPA} (punctuation inside the braces is the transcription's own), plain words
_TOK = re.compile(r"[^\s\[\{]*\{[^\}]*\}|[^\s\[]+\[[^\]]*\]|[^\s]+")


def _tokens(text):
    out = []
    for t in _TOK.findall(text):
        if '{' in t: out.append(t)
        else:
            out += re.sub(r'[,.;:!?"]', ' ', t).split()
    return out


CMU_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'cmudict', 'cmudict.dict')


def _cmu():
    """The CMU Pronouncing Dictionary (Carnegie Mellon University, BSD-2: data/cmudict/LICENSE), read directly: one entry
    per line, "word PH ON ES [# comment]", variants as "word(2)", kept in file order (as the cmudict package's dict())."""
    global _dict
    if _dict is None:
        d = {}
        with open(CMU_FILE, encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split('#')[0].split()
                if not parts: continue
                d.setdefault(re.sub(r'\(\d+\)$', '', parts[0]), []).append(parts[1:])
        _dict = d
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


def _strip(p):
    if p == 'AH0' and os.environ.get('SPEAKER_SCHWA', '0') == '1': return 'AX'
    return re.sub(r'\d', '', p)


# d34: per-syllable lexical stress (0 / 1 / 2) and word starts of the last parse (side channel for score.timeline)
STRESS, WORD_START = [], []


def _raw(word):
    """the word's phones WITH stress digits (dictionary or [override]); [] if unknown"""
    m = re.match(r"^(.*?)\{(.+)\}$", word)
    if m:
        import ipa
        return ipa.to_arpa(m.group(2))
    m = re.match(r"^(.*?)\[(.+)\]$", word)
    if m: return m.group(2).split()
    w = re.sub(r"[^a-z']", '', word.lower().replace('-', ''))
    d = _cmu()
    for key in (w, w.strip("'"), w.replace("'", '')):
        if key in d: return list(d[key][0])
    return []


def pron(word):
    """ARPAbet phones (stress digits removed) of one word token, with optional [override]. D18: with SPEAKER_SCHWA=1 an
    unstressed AH (AH0) stays apart as AX, the schwa (runs/d18)."""
    m = re.match(r"^(.*?)\{(.+)\}$", word)
    if m:
        import ipa
        return [_strip(p) for p in ipa.to_arpa(m.group(2))]
    m = re.match(r"^(.*?)\[(.+)\]$", word)
    if m:
        return [_strip(p) for p in m.group(2).split()]
    w = re.sub(r"[^a-z']", '', word.lower().replace('-', ''))
    d = _cmu()
    for key in (w, w.strip("'"), w.replace("'", '')):
        if key in d:
            return [_strip(p) for p in d[key][0]]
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
    toks = _tokens(text)
    syl = []
    del STRESS[:]; del WORD_START[:]
    for t in toks:
        sy = syllabify(pron(t))
        st = [int(d) for d in re.findall(r'[A-Z]+(\d)', ' '.join(_raw(t)))]
        STRESS.extend(st if len(st) == len(sy) else [1] * len(sy))
        WORD_START.extend([True] + [False] * (len(sy) - 1))
        syl += sy
    if len(syl) != len(notes):
        raise ValueError(f'{len(syl)} syllables but {len(notes)} notes: '
                         + ' | '.join(' '.join(o + n + c) for o, n, c in syl))
    return [(m, d, list(o), list(n), list(c)) for (m, d), (o, n, c) in zip(notes, syl)]


# C1 (iteration 1, 2026-11-05): a score from the text alone, until notes and rhythm are an input. MEASURED on the NUS-48E
# men's sung phrases (R3, research/RUNS.md): syllable period median 0.347 s (IQR 0.254-0.468, n 4071), the phrase's last
# syllable 0.69 s (0.43-1.38, n 733). Pitch: one comfortable note (MIDI 50, D3: inside the men's VocalSet row range).
SYL_S, FINAL_S, DEFAULT_MIDI = 0.347, 0.69, 50


def default_notes(text, midi=DEFAULT_MIDI):
    """one note per dictionary syllable: the singers' median period, the last syllable phrase-final"""
    toks = _tokens(text)
    n = sum(len(syllabify(pron(t))) for t in toks)
    return [(midi, SYL_S)] * (n - 1) + [(midi, FINAL_S)]


def parse_text(text, midi=DEFAULT_MIDI):
    """C1: lyrics alone -> syllables with the default score"""
    return parse(text, default_notes(text, midi))


TEST_TEXT = "Ah, the moon's ga-zing o-ver the ho-ri-zon[HH AH1 R AY1 Z AH0 N]"
TEST_NOTES = [(49, 0.55), (52, 0.40), (56, 0.55), (56, 0.40), (54, 0.45), (52, 0.40), (51, 0.45), (52, 0.40),
              (54, 0.45), (52, 0.45), (49, 1.40)]

if __name__ == '__main__':
    for s in parse(TEST_TEXT, TEST_NOTES):
        print(s)
