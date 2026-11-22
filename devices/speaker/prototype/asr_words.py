"""d37: per-word clarity. Whisper's log probability of each lyric word given the audio (teacher forcing, the tokens of the
word summed; asr_lp.py's meter split by word) — which words fail, and with the CMU phones, which sounds.
    python3 asr_words.py TAG [TAG ...]   -> research/runs/asr/TAG_words.json; prints the worst words and the phones that
                                            appear in low-scoring words more than in high-scoring ones"""
import os, sys, json, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import asr, asr_lp


def word_scores(fn, text):
    import torch
    P, M = asr_lp.model()
    feats = P(asr.load(fn), sampling_rate=16000, return_tensors='pt').input_features
    lab = P.tokenizer(' ' + text.strip(), return_tensors='pt').input_ids
    with torch.no_grad():
        logits = M(input_features=feats, labels=lab).logits[0]
    lp = torch.log_softmax(logits, -1)
    ids = lab[0].tolist(); toks = P.tokenizer.convert_ids_to_tokens(ids)
    # logits[i] predicts ids[i + 1]
    tl = [float(lp[i, ids[i + 1]]) for i in range(len(ids) - 1)]
    words, cur, cs = [], None, 0.0
    for tok, l in zip(toks[1:], tl):
        if tok.startswith('<|'): continue
        s = tok.replace('Ġ', ' ')
        if s.startswith(' ') or cur is None:
            if cur is not None: words.append((cur, cs))
            cur, cs = s.strip(), l
        else:
            cur += s; cs += l
    if cur is not None: words.append((cur, cs))
    return [(re.sub(r"[^A-Za-z']", '', w).lower(), s) for w, s in words if re.sub(r"[^A-Za-z']", '', w)]


def run(tag):
    J = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'asr', tag + '.json')))['lines']
    R = {}
    for k, r in J.items():
        fn = os.path.join(HERE, '..', 'renders', 'asr', tag, k + '.wav')
        if os.path.exists(fn): R[k] = word_scores(fn, r['ref'])
    json.dump(R, open(os.path.join(HERE, '..', 'research', 'runs', 'asr', tag + '_words.json'), 'w'), indent=1)
    return R


if __name__ == '__main__':
    import cmudict
    D = cmudict.dict()
    allw = []
    for tag in sys.argv[1:]:
        R = run(tag)
        for k, ws in R.items():
            for w, s in ws: allw.append((s, w, k, tag))
    allw.sort()
    print('worst 30 words (log p):')
    for s, w, k, tag in allw[:30]: print('  %6.2f  %-12s %-5s %s' % (s, w, k, tag))
    # phones over-represented in the worst third
    n = len(allw); lo = allw[:n // 3]; hi = allw[2 * n // 3:]
    def ph(ws):
        c = {}
        for s, w, k, t in ws:
            for p in (D.get(w, [[]])[0]):
                p = re.sub(r'\d', '', p); c[p] = c.get(p, 0) + 1
        return c
    cl, ch = ph(lo), ph(hi); tl, th = sum(cl.values()), sum(ch.values())
    rat = sorted(((cl.get(p, 0) / tl + 1e-3) / (ch.get(p, 0) / th + 1e-3), p, cl.get(p, 0), ch.get(p, 0)) for p in set(cl) | set(ch))
    print('phones: share in the worst third / in the best third (count worst, best):')
    print('  ' + '  '.join('%s %.1f (%d/%d)' % (p, r, a, b) for r, p, a, b in rat[::-1][:16]))
    print('  best: ' + '  '.join('%s %.1f' % (p, r) for r, p, a, b in rat[:8]))
