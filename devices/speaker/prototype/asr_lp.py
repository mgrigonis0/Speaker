"""d36: a smooth intelligibility meter. Whisper's greedy transcript flips on tiny changes (d36: the soprano's n3 1.00 ->
0.25 with the pitch track unchanged), so word accuracy needs many lines to judge a change. Here: the mean log
probability per token of the LYRIC given the audio (teacher forcing, the same Whisper small.en as asr.py) — how
readily the words are heard, continuous. Per line and the set mean (nats / token; higher = clearer).
    python3 asr_lp.py TAG [TAG ...]    (renders/asr/TAG/*.wav, lyrics from research/runs/asr/TAG.json)"""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import asr
_M = None


def model():
    global _M
    if _M is None:
        import torch
        from transformers import WhisperProcessor, WhisperForConditionalGeneration
        torch.set_num_threads(2)
        name = os.environ.get('ASR_MODEL', 'openai/whisper-small.en')
        _M = (WhisperProcessor.from_pretrained(name), WhisperForConditionalGeneration.from_pretrained(name).eval())
    return _M


def logprob(fn, text):
    import torch
    P, M = model()
    feats = P(asr.load(fn), sampling_rate=16000, return_tensors='pt').input_features
    lab = P.tokenizer(' ' + text.strip(), return_tensors='pt').input_ids          # <|startoftranscript|><|notimestamps|> ... <|endoftext|>
    with torch.no_grad():
        out = M(input_features=feats, labels=lab)
    # loss = mean cross-entropy over the label tokens after the first
    return -float(out.loss)


def score(tag):
    J = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'asr', tag + '.json')))['lines']
    R = {}
    for k, r in J.items():
        fn = os.path.join(HERE, '..', 'renders', 'asr', tag, k + '.wav')
        ref = r.get('ref') or r.get('text')
        if os.path.exists(fn) and ref: R[k] = logprob(fn, ref)
    return R


if __name__ == '__main__':
    base = None
    for tag in sys.argv[1:]:
        R = score(tag)
        json.dump(R, open(os.path.join(HERE, '..', 'research', 'runs', 'asr', tag + '_lp.json'), 'w'), indent=1)
        if base is None: base = R
        ks = [k for k in R if k in base]
        d = np.array([R[k] - base[k] for k in ks])
        print('%-10s mean %.3f  (vs first: %+.3f, lines better %d / worse %d by > 0.1)' % (tag, np.mean(list(R.values())), d.mean(), (d > 0.1).sum(), (d < -0.1).sum()))
