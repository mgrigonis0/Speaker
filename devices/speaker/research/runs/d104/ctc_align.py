"""Letter-level forced alignment of a known text in a recording: wav2vec2 (facebook/wav2vec2-large-960h-lv60-self,
Apache-2.0) letter probabilities every 20 ms, then the best path through the text's letters (CTC Viterbi).
align(y, sr, text) -> list of (letter, start s, end s) for every letter and word gap '|' of the text."""
import numpy as np
import numba

_M = None
MODEL = 'facebook/wav2vec2-large-960h-lv60-self'


def model():
    global _M
    if _M is None:
        import torch; torch.set_num_threads(2)
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
        _M = (Wav2Vec2Processor.from_pretrained(MODEL), Wav2Vec2ForCTC.from_pretrained(MODEL).eval())
    return _M


def logprobs(y, sr):
    import torch
    from scipy.signal import resample_poly
    x = resample_poly(np.asarray(y, float), 16000, sr) if sr != 16000 else np.asarray(y, float)
    x = (x - x.mean()) / (x.std() + 1e-9)
    P, Mo = model()
    with torch.no_grad():
        lg = Mo(torch.tensor(x, dtype=torch.float32)[None]).logits[0]
    return torch.log_softmax(lg, -1).numpy(), P.tokenizer.get_vocab()


@numba.njit(cache=True)
def _viterbi(lp, tok, blank):
    T = lp.shape[0]; L = len(tok); S = 2 * L + 1
    ext = np.full(S, blank); ext[1::2] = tok
    D = np.full((T, S), -1e30); B = np.zeros((T, S), np.int64)
    D[0, 0] = lp[0, ext[0]]; D[0, 1] = lp[0, ext[1]]
    for t in range(1, T):
        for s in range(S):
            best = D[t - 1, s]; arg = s
            if s >= 1 and D[t - 1, s - 1] > best: best = D[t - 1, s - 1]; arg = s - 1
            if s >= 2 and ext[s] != blank and ext[s] != ext[s - 2] and D[t - 1, s - 2] > best: best = D[t - 1, s - 2]; arg = s - 2
            D[t, s] = best + lp[t, ext[s]]; B[t, s] = arg
    s = S - 1 if D[T - 1, S - 1] >= D[T - 1, S - 2] else S - 2
    path = np.zeros(T, np.int64)
    for t in range(T - 1, -1, -1):
        path[t] = s; s = B[t, s]
    return path


def align(y, sr, text):
    lp, voc = logprobs(y, sr); dt = len(y) / sr / lp.shape[0]
    chars = list('|'.join(text.upper().split()))
    tok = np.array([voc[c] for c in chars], np.int64)
    path = _viterbi(lp.astype(np.float64), tok, voc['<pad>'])
    out = []
    for k, c in enumerate(chars):
        fr = np.where(path == 2 * k + 1)[0]
        out.append([c, fr[0] * dt, (fr[-1] + 1) * dt] if len(fr) else [c, np.nan, np.nan])
    # a letter the path skipped (shared frames are impossible in CTC, but a repeat can be absorbed): interpolate
    t = np.array([o[1] for o in out]); ok = ~np.isnan(t)
    for k in np.where(~ok)[0]:
        out[k][1] = out[k][2] = float(np.interp(k, np.where(ok)[0], t[ok]))
    return out
