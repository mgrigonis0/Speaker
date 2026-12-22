"""wd1: a finer reading than right / wrong. For every sung consonant, the recogniser's log odds of that sound against its best rival
consonant, at the aligned place (best 20 ms frame of its span +- 20 ms). Paired against the first tag, token by token.
margin.py BASE TAG ... [--lines d1,d2]   -> per group: mean margin (nats), change +- standard error, share above 0"""
import sys, os, re
import numpy as np
sys.argv, A = ['phones.py', '/nonexistent/*'], sys.argv[1:]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import phones as PH
import torch
from scipy.io import wavfile
from scipy.signal import resample_poly
SL = {'T': 't ɾ ʔ', 'D': 'd ɾ', 'CH': 'tʃ', 'JH': 'dʒ', 'S': 's', 'Z': 'z', 'SH': 'ʃ', 'DH': 'ð', 'TH': 'θ', 'N': 'n', 'M': 'm', 'NG': 'ŋ', 'P': 'p', 'B': 'b', 'K': 'k', 'G': 'ɡ',
      'F': 'f', 'V': 'v', 'HH': 'h', 'R': 'ɹ r ɚ', 'L': 'l', 'W': 'w', 'Y': 'j'}
VOC = {s: i for i, s in PH.V.items()}; ID = {p: [VOC[s] for s in v.split() if s in VOC] for p, v in SL.items()}
G = {'t d': 'T D', 'ch j': 'CH JH', 'sh': 'SH', 's z': 'S Z', 'th dh': 'TH DH', 'n m ng': 'N M NG', 'p b k g': 'P B K G', 'f v': 'F V', 'l r w y h': 'L R W Y HH'}
def tokens(f, text):
    sr, y = wavfile.read(f); y = resample_poly(y.astype(float), 16000, sr); ph = PH.ph_of(text); al = PH.AL.align(y, ph); out = []
    with torch.no_grad(): L = torch.log_softmax(PH.M(torch.tensor((y - y.mean()) / y.std(), dtype=torch.float32)[None]).logits[0], -1).numpy()
    dt = len(y) / 16000 / len(L); C = {p: np.logaddexp.reduce(L[:, i], 1) for p, i in ID.items()}
    for (p, a, b, _) in al:
        if p not in ID: continue
        i, j = max(0, int(a / dt) - 1), min(len(L), int(b / dt) + 2); own = C[p][i:j]; riv = np.max([C[q][i:j] for q in ID if q != p], 0)
        k = int(np.argmax(np.logaddexp(own, riv))); out.append((p, float(np.clip(own[k] - riv[k], -8, 8))))
    return out
if __name__ == '__main__':
    lines = None
    if '--lines' in A: q = A.index('--lines'); lines = A[q + 1].split(','); A = A[:q] + A[q + 2:]
    print('%-10s %-6s' % ('', ''), ' '.join('%14s' % g for g in G), '%16s' % 'all')
    for sx in ('male', 'female'):
        R = {}
        for t in A:
            d = '/home/claude/data/wd1%s' % ('' if t == 'today' else '_' + t); ks = lines or sorted(k for k in PH.ALL if os.path.exists('%s/%s_%s.wav' % (d, sx, k)))
            R[t] = [(k, n, p, m) for k in ks for n, (p, m) in enumerate(tokens('%s/%s_%s.wav' % (d, sx, k), PH.ALL[k]))]
            B = {(k, n): m for k, n, p, m in R[A[0]]}; row = []
            for S in list(G.values()) + [' '.join(G.values())]:
                x = [(m, m - B[(k, n)]) for k, n, p, m in R[t] if p in S.split() and (k, n) in B]; x = np.array(x).reshape(-1, 2)
                row.append('%+4.1f %+4.1f~%.1f' % (x[:, 0].mean(), x[:, 1].mean(), x[:, 1].std() / max(1, len(x)) ** .5) if len(x) else '-')
            print('%-10s %-6s' % (t, sx), ' '.join('%14s' % r for r in row), flush=True)
