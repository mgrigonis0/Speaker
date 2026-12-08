"""sp1 stages A-B: spoken English (LibriTTS-R train-clean-100, CC BY 4.0) -> per utterance: phones (CMU via
prototype/lyrics.py, with stress, words and punctuation), phone times (CTC forced alignment, wav2vec2 espeak phonemes, as
d105, with pauses split off by energy), and WORLD features every 5 ms at 24 kHz (f0 by harvest, coded spectral envelope
60 dims, coded aperiodicity). Raw audio is not kept.
    python3 -I sp_prep.py SHARD.parquet [MAX_PER_SPEAKER_S=420]  -> /home/claude/data/sp/feat/<id>.npz, speakers.json"""
import os, sys, json, re, io, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO); sys.path.insert(0, os.path.join(HERE, '..', 'd105')); sys.path.insert(0, os.path.join(HERE, '..', 'd104'))
import soundfile as sf, pyworld as pw
from scipy.signal import resample_poly
import lyrics as LY
import d105_align as AL
OUT = '/home/claude/data/sp/feat'; os.makedirs(OUT, exist_ok=True)
FS = 24000; FP = 5.0; MGC = 60


def words_of(text):
    """words with the punctuation that follows each (',' ';' ':' '.' '?' '!' or '')"""
    out = []
    for m in re.finditer(r"([A-Za-z][A-Za-z']*)([^A-Za-z']*)", text):
        p = re.sub(r'[^,;:.?!]', '', m.group(2)); out.append((m.group(1).lower(), p[-1] if p else ''))
    return out


def phones_of(words):
    ph = []
    for wi, (w, pu) in enumerate(words):
        try:
            pr = LY.pron(w)
        except KeyError:
            return None
        if not pr: return None
        for j, p in enumerate(pr):
            st = int(p[-1]) if p[-1].isdigit() else -1
            ph.append(dict(p=re.sub(r'\d', '', p), stress=st, w=wi, wpos=j, wlen=len(pr), punct=pu if j == len(pr) - 1 else ''))
    return ph


def pauses(y, sr, al, ph):
    """split silence (>= 50 ms, 35 dB under the utterance's loud frames) off the end of word-final phones"""
    n = int(0.01 * sr); e = np.array([np.mean(y[i:i + n] ** 2) for i in range(0, len(y) - n, n)]) + 1e-12
    e = 10 * np.log10(e); thr = np.percentile(e, 95) - 35; sil = e < thr
    out = []
    for a, q in zip(al, ph):
        p, s, t, c = a; out.append(dict(q, s=s, e=t, conf=c))
        if q['wpos'] == q['wlen'] - 1:
            i1 = int(t / 0.01); i0 = i1
            while i0 - 1 > int(s / 0.01) + 3 and i0 - 1 < len(sil) and sil[i0 - 1]: i0 -= 1
            if (i1 - i0) * 0.01 >= 0.05:
                out[-1]['e'] = i0 * 0.01; out.append(dict(p='pau', stress=-1, w=q['w'], wpos=-1, wlen=0, punct=q['punct'], s=i0 * 0.01, e=t, conf=1.0))
    return out


def world(y):
    y = y.astype(np.float64)
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=500, frame_period=FP)
    sp = pw.cheaptrick(y, f0, t, FS); ap = pw.d4c(y, f0, t, FS)
    return f0.astype(np.float32), pw.code_spectral_envelope(sp, FS, MGC).astype(np.float32), pw.code_aperiodicity(ap, FS).astype(np.float32)


def main():
    import pyarrow.parquet as pq
    f = pq.ParquetFile(sys.argv[1]); cap = float(sys.argv[2]) if len(sys.argv) > 2 else 420.0
    spk_f = '/home/claude/data/sp/speakers_%s.json' % os.path.basename(sys.argv[1]).split('.')[0]
    S = json.load(open(spk_f)) if os.path.exists(spk_f) else {}
    t0 = time.time(); n = 0
    for g in range(f.num_row_groups):
        T = f.read_row_group(g).to_pylist()
        for r in T:
            sid = r['speaker_id']; fo = os.path.join(OUT, r['id'] + '.npz')
            if os.path.exists(fo): continue
            if S.get(sid, {}).get('dur', 0) >= cap: continue
            y, sr = sf.read(io.BytesIO(r['audio']['bytes']))
            if y.ndim > 1: y = y.mean(1)
            if sr != FS: y = resample_poly(y, FS, sr)
            if len(y) < 1.0 * FS or len(y) > 20 * FS: continue
            wd = words_of(r['text_normalized']); ph = phones_of(wd)
            if not ph: continue
            y16 = resample_poly(y, 2, 3)
            al = AL.align(y16, [q['p'] for q in ph])
            if al is None: continue
            seg = pauses(y16, 16000, al, ph)
            f0, mgc, bap = world(y)
            np.savez_compressed(fo, f0=f0, mgc=mgc, bap=bap, seg=json.dumps(seg), words=json.dumps(wd), text=r['text_normalized'], spk=sid)
            v = f0[f0 > 0]
            s = S.setdefault(sid, dict(dur=0.0, n=0, f0=[])); s['dur'] += len(y) / FS; s['n'] += 1
            if len(v): s['f0'].append(float(np.median(v)))
            n += 1
            if n % 20 == 0:
                json.dump(S, open(spk_f, 'w')); print('%d utts, %.0f s audio done in %.0f s' % (n, sum(x['dur'] for x in S.values()), time.time() - t0), flush=True)
    json.dump(S, open(spk_f, 'w'))


if __name__ == '__main__':
    main()
