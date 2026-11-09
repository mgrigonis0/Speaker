"""R41 (2026-11-09): an independent listener trained on human speech. wav2vec2 lv-60 espeak (CTC, IPA phones; Xu, Baevski & Auli
2021, facebook/wav2vec2-lv-60-espeak-cv-ft; weights cached in /home/claude/data/hf, never in git). For each labelled phone
interval: the frame posteriors (blank removed) summed over the interval -> is the right phone the top token, and what share of the
non-blank mass does it get. It scores what a recognizer of human speech hears in the sound; it cannot see timing or naturalness.
"""
import os
import numpy as np

MODEL = 'facebook/wav2vec2-lv-60-espeak-cv-ft'
CACHE = os.environ.get('HF_HOME_SPEAKER', '/home/claude/data/hf')
# ARPAbet (NUS / CMU labels, lower case) -> espeak IPA tokens counted as "heard right" (English allophones included)
OK = {'aa': 'ɑː ɑ a ɒ', 'ae': 'æ a', 'ah': 'ʌ ə ɐ', 'ao': 'ɔː ɔ ɑː ɒ', 'aw': 'aʊ', 'ay': 'aɪ', 'eh': 'ɛ e', 'er': 'ɚ ɜː ɜ',
      'ey': 'eɪ e', 'ih': 'ɪ i ᵻ', 'iy': 'iː i', 'ow': 'oʊ o əʊ', 'oy': 'ɔɪ', 'uh': 'ʊ', 'uw': 'uː u',
      'b': 'b', 'ch': 'tʃ', 'd': 'd ɾ', 'dh': 'ð', 'f': 'f', 'g': 'ɡ', 'hh': 'h', 'jh': 'dʒ', 'k': 'k', 'l': 'l əl ɫ',
      'm': 'm', 'n': 'n', 'ng': 'ŋ', 'p': 'p', 'r': 'ɹ r ɾ ɚ', 's': 's', 'sh': 'ʃ', 't': 't ɾ', 'th': 'θ', 'v': 'v',
      'w': 'w', 'y': 'j', 'z': 'z', 'zh': 'ʒ'}
_M = {}


def _load():
    if not _M:
        import torch
        import json
        from transformers import Wav2Vec2ForCTC
        from huggingface_hub import hf_hub_download
        torch.set_num_threads(2)
        _M['model'] = Wav2Vec2ForCTC.from_pretrained(MODEL, cache_dir=CACHE).eval()
        v = json.load(open(hf_hub_download(MODEL, 'vocab.json', cache_dir=CACHE)))   # tokens only (no phonemizer needed)
        _M['vocab'] = v; _M['inv'] = {i: t for t, i in v.items()}
    return _M


def posteriors(x, sr):
    """-> (frames x vocab) posteriors at 50 Hz, frame times (s)"""
    import torch
    from scipy.signal import resample_poly
    m = _load()
    y = resample_poly(np.asarray(x, float), 16000, sr) if sr != 16000 else np.asarray(x, float)
    y = (y - y.mean()) / (y.std() + 1e-9)
    with torch.no_grad():
        lg = m['model'](torch.tensor(y, dtype=torch.float32)[None]).logits[0]
    P = torch.softmax(lg, -1).numpy()
    return P, (np.arange(len(P)) + 0.5) * 0.02


def score(P, t, seg):
    """per labelled phone (a, b, arpa): top non-blank token over the interval (±1 frame), right or not, share of the right ones"""
    m = _load(); v = m['vocab']; inv = m['inv']
    blank = v['<pad>']; skip = {v[k] for k in ('<pad>', '<s>', '</s>', '<unk>') if k in v}
    out = []
    for a, b, p in seg:
        sel = (t >= a - 0.02) & (t <= b + 0.02)
        if not sel.any() or p not in OK:
            continue
        s = P[sel].sum(0).copy()
        for k in skip: s[k] = 0.0
        tot = s.sum() + 1e-12
        ok = [v[q] for q in OK[p].split() if q in v]
        top = int(np.argmax(s))
        out.append(dict(ph=p, a=a, b=b, top=inv[top], right=top in ok, share=float(s[ok].sum() / tot),
                        speech=float(1 - P[sel][:, blank].mean())))
    return out


def summary(rows, kinds=None):
    r = [w for w in rows if kinds is None or w['ph'] in kinds]
    return dict(n=len(r), right=float(np.mean([w['right'] for w in r])) if r else float('nan'),
                share=float(np.mean([w['share'] for w in r])) if r else float('nan'))
