"""d48: which nasal does a listener-model hear? A phone recognizer (wav2vec2 lv-60 espeak, IPA, 20 ms CTC frames) on
whole utterances; for every labelled m / n / ng (singers' hand labels, our plan's times) the nasal phones it emits in
the token's span +-40 ms (first one nearest the middle) -> a confusion table (heard m / n / ŋ / none) per place.
    python3 d48_phones.py nus gt ours:TAG ...      (men, sung)   -> research/runs/d48/phones_<src>.parquet"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, torch
from scipy.signal import resample_poly
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M = 'facebook/wav2vec2-lv-60-espeak-cv-ft'
torch.set_num_threads(2)
_P = _N = None
NASIPA = {'m': 'm', 'n': 'n', 'ŋ': 'ng', 'ɲ': 'n', 'ɱ': 'm', 'ɴ': 'ng'}


def recog(x, sr):
    global _P, _N
    if _P is None:
        _P = Wav2Vec2Processor.from_pretrained(M); _N = Wav2Vec2ForCTC.from_pretrained(M).eval()
    from math import gcd
    g = gcd(int(sr), 16000); y = resample_poly(x, 16000 // g, int(sr) // g).astype(np.float32)
    iv = _P(y, sampling_rate=16000, return_tensors='pt').input_values
    with torch.no_grad(): lg = _N(iv).logits[0]
    ids = lg.argmax(-1).numpy(); out = []; prev = -1
    for i, k in enumerate(ids):
        if k != prev and k != _P.tokenizer.pad_token_id:
            out.append((i * 0.02, _P.tokenizer.convert_ids_to_tokens(int(k))))
        prev = k
    return out


def nas_heard(ph, a, b):
    m = 0.5 * (a + b); c = [(abs(t - m), p) for t, p in ph if a - 0.04 <= t <= b + 0.04 and p in NASIPA]
    return NASIPA[min(c)[1]] if c else 'none'


if __name__ == '__main__':
    for src in sys.argv[1:]:
        rows = []
        for u in C.utterances(src):
            if u['sex'] != 'M' or u['mode'] != 'sung': continue
            nas = [(a, b, p) for a, b, p in u['phones'] if p in ('m', 'n', 'ng')]
            if not nas: continue
            try:
                x, sr = u['load'](); ph = recog(np.asarray(x, float), sr)
            except Exception as e:
                print('skip', u['id'], e); continue
            for i, (a, b, p) in enumerate(u['phones']):
                if p not in ('m', 'n', 'ng'): continue
                prv = u['phones'][i - 1][2] if i else 'sil'; nxt = u['phones'][i + 1][2] if i + 1 < len(u['phones']) else 'sil'
                rows.append(dict(id=u['id'], t0=a, ph=p, prev=prv, next=nxt, heard=nas_heard(ph, a, b),
                                 near=' '.join(q for t, q in ph if a - 0.15 <= t <= b + 0.15)))
        d = pd.DataFrame(rows); d.to_parquet(os.path.join(HERE, '..', 'research', 'runs', 'd48', 'phones_%s.parquet' % src.replace(':', '_')))
        print('==', src, len(d))
        print(pd.crosstab(d.ph, d.heard, normalize='index').round(2).assign(count=d.groupby('ph').size()).to_string())
