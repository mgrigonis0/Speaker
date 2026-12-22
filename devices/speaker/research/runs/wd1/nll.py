"""wd1: how well a listener with a dictionary follows the words: Whisper small.en's mean log probability per token of the true text given the sound
(teacher forced; smooth, unlike its word count). score(files_texts) -> list. nll.py TAG .. prints per voice"""
import os, sys, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import newlines as NL, devlines as DL; sys.path.insert(0, NL.PROTO)
ALL = {**NL.LINES, **DL.LINES, **DL.CHECK, 'row': 'row row row your boat gently down the stream'}
_W = None
def model():
    global _W
    if _W is None:
        import torch; from transformers import WhisperForConditionalGeneration, WhisperProcessor
        p = os.environ.get('ASR_MODEL', '/home/claude/data/m/wh'); _W = (WhisperProcessor.from_pretrained(p), WhisperForConditionalGeneration.from_pretrained(p).eval())
    return _W
def score(items, bs=8):
    """items: [(wav path or 16 kHz array, text)] -> mean log prob per token (nats), averaged over 'text' as a sentence"""
    import torch, asr
    P, M = model(); out = []
    for i in range(0, len(items), bs):
        b = items[i:i + bs]; X = [asr.load(x) if isinstance(x, str) else x for x, _ in b]
        F = P(X, sampling_rate=16000, return_tensors='pt').input_features
        T = [P.tokenizer.encode(' ' + t[0].upper() + t[1:] + '.', add_special_tokens=False) for _, t in b]; pre = P.tokenizer.convert_tokens_to_ids(['<|startoftranscript|>', '<|notimestamps|>']); eos = P.tokenizer.eos_token_id
        n = max(len(t) for t in T) + 2; ids = torch.full((len(b), n), eos)
        for j, t in enumerate(T): ids[j, :2 + len(t)] = torch.tensor(pre + t)
        with torch.no_grad(): L = torch.log_softmax(M(input_features=F, decoder_input_ids=ids).logits, -1)
        for j, t in enumerate(T): out.append(float(np.mean([max(-10, float(L[j, 1 + k, w])) for k, w in enumerate(t[:-1])])))      # the full stop left out
    return out
if __name__ == '__main__':
    A = sys.argv[1:]; K = None
    if '--lines' in A: q = A.index('--lines'); K = A[q + 1].split(','); A = A[:q] + A[q + 2:]
    B = {}
    for t in A:
        for sx in ('male', 'female'):
            I = [(k, '/home/claude/data/wd1%s/%s_%s.wav' % ('' if t == 'today' else '_' + t, sx, k)) for k in (K or ALL)]; I = [(k, f) for k, f in I if os.path.exists(f)]
            if not I: continue
            s = dict(zip([k for k, _ in I], score([(f, ALL[k]) for k, f in I]))); B.setdefault(sx, s); d = np.array([s[k] - B[sx][k] for k in s if k in B[sx]])
            print('%-10s %-6s n %2d  log p / token %.2f  change %+.2f ~ %.2f | %s' % (t, sx, len(s), np.mean(list(s.values())), d.mean() if len(d) else 0, d.std() / max(1, len(d)) ** .5 if len(d) else 0, ' '.join('%s%.1f' % q for q in s.items())), flush=True)
