"""d105: every real singing take we may use, cut into phrases and aligned phoneme by phoneme.
    python3 -I d105_align.py [ONLY_SUBSTRING]   -> /home/claude/data/d105/<take>.json (skips takes already done)
Sources (all CC BY 4.0): LM-SSD close mic C0, singer 4F (all 12 takes), 2M (T2, T5: 6) and 1M (T2: 6) (3F excluded: user, phasing
wobble); AlbumDB lead vocals; VocalSet "row" excerpts (straight, vibrato), 20 singers, 11 women.
Per take: phrases split at silences (>= 0.2 s, 45 dB under the take's loudest), Whisper small.en text per phrase
(LM-SSD: kept only if >= 80 % of its words are in the song's lyrics; VocalSet: the known lyric), the words' phonemes
from the CMU dictionary (prototype/lyrics.py), then CTC forced alignment with facebook/wav2vec2-lv-60-espeak-cv-ft
(Apache-2.0, phoneme symbols every 20 ms). Each phoneme: start, end, mean posterior of its symbol (alignment
confidence)."""
import os, sys, json, glob, re
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); sys.path.insert(0, os.path.join(HERE, '..', 'd104'))
import asr, lyrics as LY
from ctc_align import _viterbi
OUT = '/home/claude/data/d105'; os.makedirs(OUT, exist_ok=True)
A = '/home/claude/data/lmssd/LM-SSD/'
ROW = 'row row row your boat gently down the stream merrily merrily merrily merrily life is but a dream'
IPA = dict(AA='ɑː', AE='æ', AH='ʌ', AO='ɔː', AW='aʊ', AY='aɪ', EH='ɛ', ER='ɜː', EY='eɪ', IH='ɪ', IY='iː', OW='oʊ', OY='ɔɪ',
           UH='ʊ', UW='uː', B='b', CH='tʃ', D='d', DH='ð', F='f', G='ɡ', HH='h', JH='dʒ', K='k', L='l', M='m', N='n',
           NG='ŋ', P='p', R='ɹ', S='s', SH='ʃ', T='t', TH='θ', V='v', W='w', Y='j', Z='z', ZH='ʒ')
MODEL = 'facebook/wav2vec2-lv-60-espeak-cv-ft'


def takes():
    T = []
    for f in sorted(glob.glob(A + 'audio/*_CM_C0_*.wav')):
        b = os.path.basename(f); sg, tk = b.split('_')[4], b.split('_')[5][:2]
        if sg == '4F' or (sg == '2M' and tk in ('T2', 'T5')) or (sg == '1M' and tk == 'T2'):
            T.append(dict(id=b[:-4], f=f, src='lmssd', singer=sg, lyr=A + 'lyrics/' + b.split('_')[1] + '.txt'))
    for f in sorted(glob.glob('/home/claude/data/albumdb/stems_raw/*/vox_lead.wav')):
        T.append(dict(id='album_' + os.path.basename(os.path.dirname(f))[:2], f=f, src='albumdb', singer='albumM', lyr=None))
    for f in sorted(glob.glob('/home/claude/data/vocalset/data_by_singer/*/excerpts/*/*row*.wav')):
        if 'spoken' in f: continue
        sg = f.split('/')[-4]; T.append(dict(id='vs_' + sg + '_' + f.split('/')[-2], f=f, src='vocalset', singer=sg, lyr=None))
    return T


_M = None
def model():
    global _M
    if _M is None:
        import torch; torch.set_num_threads(2)
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
        _M = (Wav2Vec2Processor.from_pretrained(MODEL), Wav2Vec2ForCTC.from_pretrained(MODEL).eval())
    return _M


def phrases(x, sr):
    e = np.convolve(x ** 2, np.ones(int(0.02 * sr)) / int(0.02 * sr), 'same'); e = 10 * np.log10(e + 1e-20)
    on = e > np.percentile(e, 99.5) - 45; idx = np.where(np.diff(on.astype(int)))[0]
    b = np.r_[0, idx + 1, len(x)]; runs = [(b[i], b[i + 1], on[b[i]]) for i in range(len(b) - 1)]
    segs = []; cur = None
    for a, c, v in runs:
        if v:
            cur = [a, c] if cur is None else [cur[0], c]
        elif cur is not None and (c - a) >= 0.2 * sr:
            segs.append(cur); cur = None
    if cur: segs.append(cur)
    out = []
    for a, c in segs:                       # long ones split at their quietest point, short ones dropped
        stack = [(a, c)]
        while stack:
            a_, c_ = stack.pop()
            if (c_ - a_) / sr > 12:
                m = a_ + int(2 * sr) + int(np.argmin(e[a_ + int(2 * sr):c_ - int(2 * sr)])); stack += [(m, c_), (a_, m)]
            elif (c_ - a_) / sr >= 1.0:
                out.append((max(0, a_ - int(0.05 * sr)), min(len(x), c_ + int(0.05 * sr))))
    return sorted(out)


def align(y16, phs):
    import torch
    P, Mo = model(); voc = P.tokenizer.get_vocab()
    with torch.no_grad():
        lp = torch.log_softmax(Mo(torch.tensor((y16 - y16.mean()) / (y16.std() + 1e-9), dtype=torch.float32)[None]).logits[0], -1).numpy()
    tok = np.array([voc[IPA[p]] for p in phs], np.int64)
    if lp.shape[0] < 2 * len(tok) + 1: return None
    path = _viterbi(lp.astype(np.float64), tok, voc['<pad>']); dt = len(y16) / 16000 / lp.shape[0]
    out = []
    for k in range(len(tok)):
        fr = np.where(path == 2 * k + 1)[0]
        out.append([float(fr[0] * dt), float((fr[-1] + 1) * dt), float(np.exp(lp[fr, tok[k]]).mean())] if len(fr) else None)
    # a phoneme's span: from its symbol to the next phoneme's symbol (CTC marks a symbol only where it is recognised)
    st = [o[0] if o else np.nan for o in out]; ok = ~np.isnan(np.array(st, float))
    st = np.interp(np.arange(len(st)), np.where(ok)[0], np.array(st)[ok]) if ok.any() else None
    if st is None: return None
    en = np.r_[st[1:], out[-1][1] if out[-1] else st[-1] + 0.1]
    return [[phs[k], float(st[k]), float(max(en[k], st[k] + 0.02)), out[k][2] if out[k] else 0.0] for k in range(len(phs))]


def run(t):
    fo = os.path.join(OUT, t['id'] + '.json')
    if os.path.exists(fo): return
    sr, x = wavfile.read(t['f']); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1); x /= np.abs(x).max() + 1e-9
    lyr = set(re.sub(r"[^a-z' ]", ' ', open(t['lyr']).read().lower()).split()) if t['lyr'] else None
    res = []
    segs = phrases(x, sr)
    if t['src'] == 'vocalset' and segs: segs = [(segs[0][0], segs[-1][1])]       # one sung lyric per file
    for a, b in segs:
        y16 = resample_poly(x[a:b], 16000, sr) if sr != 16000 else x[a:b]
        if t['src'] == 'vocalset':
            txt = ROW
        else:
            txt = asr.pipe()({'raw': (y16 / (np.abs(y16).max() + 1e-9) * 0.9).astype(np.float32), 'sampling_rate': 16000},
                             generate_kwargs=dict(num_beams=1))['text'].strip()
        w = asr.words(txt)
        if not w or (lyr is not None and np.mean([u in lyr for u in w]) < 0.8): continue
        try:
            pw = [(i, [re.sub(r'\d', '', p) for p in LY.pron(u)]) for i, u in enumerate(w)]
        except KeyError:
            continue
        phs = [p for i, ps in pw for p in ps]; wid = [i for i, ps in pw for p in ps]
        al = align(y16, phs)
        if al is None: continue
        res.append(dict(t0=a / sr, t1=b / sr, text=' '.join(w), ph=[[p, wi, s + a / sr, e + a / sr, c] for (p, s, e, c), wi in zip(al, wid)]))
    json.dump(dict(take=t, sr=sr, phrases=res), open(fo, 'w'))
    print(t['id'], len(res), 'phrases', sum(len(r['ph']) for r in res), 'phonemes', flush=True)


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else ''
    for t in takes():
        if only in t['id']: run(t)
