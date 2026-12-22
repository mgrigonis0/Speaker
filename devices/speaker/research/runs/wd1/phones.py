"""wd1: which sounds are lost. A phoneme recogniser with no word knowledge (wav2vec2 espeak, as d105) reads each line freely; its
symbols are matched to the sung phonemes (edit distance). Ours: Row + 8 new lines, both voices. Real: the Row start line of the
20 VocalSet singers, the same recogniser. Prints per sound: heard right, and what it became. -> phones.json"""
import os, sys, json, glob, re, collections
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'lr8'))
import newlines as NL, devlines as DL; DL.LINES.update(DL.CHECK); DL.LINES.update(DL.CHECK)
ALL = {**NL.LINES, **DL.LINES}
from align_local import AL
import lyrics as LY, torch
P, M = AL.model(); V = {i: s for s, i in P.tokenizer.get_vocab().items()}
SAME = {'ɾ': ('T', 'D'), 'ɚ': ('ER', 'R', 'AH'), 'ɹ': ('R', 'ER'), 'tʃ': ('CH',), 'dʒ': ('JH',), 'ɡ': ('G',), 'g': ('G',), 't': ('T',), 'ʔ': ('T',), 'ᵻ': ('IH',)}
IPA = {v: k for k, v in AL.IPA.items()}; VO = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
def ok(p, s): return IPA.get(s) == p or p in SAME.get(s, ())
def isv(s): return IPA.get(s) in VO or any(c in 'aeiouɪʊəɛɔʌæɑɐɜɚᵻoː' for c in s)
def cost(p, s):
    if ok(p, s): return 0
    return 1.0 if (p in VO) == isv(s) else 2.5
def read(y, sr):
    y = resample_poly(y.astype(float), 16000, sr)
    with torch.no_grad(): L = M(torch.tensor((y - y.mean()) / y.std(), dtype=torch.float32)[None]).logits[0].argmax(-1).numpy()
    q = [V[i] for k, i in enumerate(L) if k == 0 or i != L[k - 1]]; return [s for s in q if s not in ('<pad>', '<s>', '</s>', '<unk>', '|')]
def match(ph, hs):
    n, m = len(ph), len(hs); C = np.zeros((n + 1, m + 1)); C[:, 0] = np.arange(n + 1); C[0] = np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1): C[i, j] = min(C[i - 1, j] + 1, C[i, j - 1] + 1, C[i - 1, j - 1] + cost(ph[i - 1], hs[j - 1]))
    out = []; i, j = n, m
    while i > 0:
        if j > 0 and C[i, j] == C[i - 1, j - 1] + cost(ph[i - 1], hs[j - 1]): out.append((ph[i - 1], hs[j - 1])); i -= 1; j -= 1
        elif C[i, j] == C[i - 1, j] + 1: out.append((ph[i - 1], '-')); i -= 1
        else: j -= 1
    return out[::-1]
def ph_of(t): return [re.sub(r'\d', '', p) for w in t.split() for p in LY.pron(w)]
ROW = 'row row row your boat gently down the stream'; J = []
for f in sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/data/wd1/*.wav')):
    b = os.path.basename(f)[:-4]; sr, y = wavfile.read(f); hs = read(y, sr); t = ALL.get(b.split('_')[1], ROW)
    J.append(dict(who='ours_' + b.split('_')[0], line=b.split('_')[1], heard=' '.join(hs), pairs=match(ph_of(t), hs)))
if len(sys.argv) < 2:
    for jf in sorted(glob.glob('/home/claude/data/d105/vs_*_straight.json')):
        d = json.load(open(jf)); ph = [q for q in d['phrases'][0]['ph'] if q[1] < 9]; sr, y = wavfile.read(d['take']['f'])
        y = y[int(max(0, ph[0][2] - .2) * sr):int((ph[-1][3] + .1) * sr)]; hs = read(y, sr); s = d['take']['singer']
        J.append(dict(who='real_' + s.rstrip('0123456789'), line='row', heard=' '.join(hs), pairs=match(ph_of(ROW), hs)))
    json.dump(J, open(os.path.join(HERE, 'phones.json'), 'w'), ensure_ascii=False, indent=0)
def table(sel):
    T = collections.defaultdict(list)
    for j in J:
        if sel(j):
            for p, s in j['pairs']: T[p].append((ok(p, s), s))
    return T
def share(T, S): x = [a for p in S for a, _ in T.get(p, [])]; return '%3.0f%% (%d)' % (100 * np.mean(x), len(x)) if x else '  -'
G = {'b d g': 'B D G', 'p t k': 'P T K', 'ch j': 'CH JH', 'fric': 'F V TH DH S Z SH HH', 'nasal': 'M N NG', 'l r w y': 'L R W Y', 'vowels': ' '.join(VO)}
A = [('ours man, new', lambda j: j['who'] == 'ours_male' and j['line'] != 'row'), ('ours woman, new', lambda j: j['who'] == 'ours_female' and j['line'] != 'row'),
     ('ours, row', lambda j: j['who'][:4] == 'ours' and j['line'] == 'row'), ('real men, row', lambda j: j['who'] == 'real_male'), ('real women, row', lambda j: j['who'] == 'real_female')]
print('%-9s' % '', ' '.join('%16s' % n for n, _ in A)); TT = [table(s) for _, s in A]
for g, S in G.items(): print('%-9s' % g, ' '.join('%16s' % share(T, S.split()) for T in TT))
for n, T in zip(('man', 'woman'), TT[:2]):
    print(n, '; '.join('%s %d/%d -> %s' % (p, sum(a for a, _ in T[p]), len(T[p]), ' '.join('%s%s' % (s, c if c > 1 else '') for s, c in collections.Counter(s for a, s in T[p] if not a).most_common(5))) for p in 'B D G P T K CH JH R L TH DH V S'.split() if p in T))
