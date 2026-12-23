"""wd2: nll.py, quick: Whisper's encoder cut to 8 s and four processes (40 lines in about half a minute). Also per word.
nlq.py SEX KEYS TAG [TAG ..]  (KEYS: e1-e40 or a,b,c)   prints mean log p / token per tag, paired change against the first; nlq_words.json holds every word's score"""
import os, sys, json, re, numpy as np, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); CTX = 400; _M = None
def one(a):
    global _M
    f, tx = a; import torch, soundfile as sf; from scipy.signal import resample_poly
    if _M is None:
        torch.set_num_threads(1); from transformers import WhisperForConditionalGeneration as G, WhisperProcessor as Pr
        p = '/home/claude/data/m/wh'; m = G.from_pretrained(p).eval(); e = m.model.encoder; e.embed_positions = torch.nn.Embedding.from_pretrained(e.embed_positions.weight[:CTX].clone()); m.config.max_source_positions = CTX; e.config.max_source_positions = CTX; e.max_source_positions = CTX; _M = (Pr.from_pretrained(p), m)
    P, m = _M; y, sr = sf.read(f); x = resample_poly(y, 160, sr // 100).astype(np.float32); x = x / np.abs(x).max() * .8; assert len(x) < CTX * 320, f
    F = P(x, sampling_rate=16000, return_tensors='pt').input_features[:, :, :2 * CTX]; T = P.tokenizer; t = T.encode(' ' + tx[0].upper() + tx[1:] + '.', add_special_tokens=False); pre = T.convert_tokens_to_ids(['<|startoftranscript|>', '<|notimestamps|>'])
    with torch.inference_mode(): L = torch.log_softmax(m(input_features=F, decoder_input_ids=torch.tensor([pre + t])).logits[0], -1)
    s = [max(-10, float(L[1 + k, w])) for k, w in enumerate(t[:-1])]; W = []
    for k, w in enumerate(t[:-1]):
        c = T.decode([w])
        if c[0] == ' ' or not W: W.append([c.strip().lower(), s[k]])
        else: W[-1][0] += c; W[-1][1] += s[k]
    return float(np.mean(s)), W
def keys(a): m = re.match(r'([a-z]+)(\d+)-[a-z]+(\d+)$', a); return ['%s%d' % (m[1], i) for i in range(int(m[2]), int(m[3]) + 1)] if m else a.split(',')
if __name__ == '__main__':
    import newlines as NL, devlines as DL; A = {**NL.LINES, **DL.LINES, **DL.CHECK}; sx, K, TG = sys.argv[1], sum((keys(k) for k in sys.argv[2].split('+')), []), sys.argv[3:]
    J = [('/home/claude/data/wd1_%s/%s_%s.wav' % (t, sx, k), A[k]) for t in TG for k in K]
    with mp.get_context('spawn').Pool(4) as p: R = p.map(one, J, chunksize=4)
    S = np.array([r[0] for r in R]).reshape(len(TG), len(K)); W = {}
    for i, t in enumerate(TG): d = S[i] - S[0]; print('%-12s %s n %d  log p / token %.3f   change %+.3f ~ %.3f  (%d of %d better)' % (t, sx, len(K), S[i].mean(), d.mean(), d.std() / len(K) ** .5, (d > 0).sum(), len(K))); W[t] = {k: R[i * len(K) + j][1] for j, k in enumerate(K)}
    json.dump(W, open('/tmp/nlq_words.json', 'w'))
