"""D23 (2026-11-18): one library of real English words, sung and spoken, with their phones and times.
  sung    NUS-48E sing (the six atlas men + all), GTSinger English (EN-Tenor-1, EN-Alto-1/2, all technique groups)
  spoken  NUS-48E read (the same singers reading the same lyrics), GTSinger Paired_Speech_Group, LibriSpeech
          (dev-clean, test-clean, train-clean-100 shards 0-3; MFA word / phone alignments from gilkeyio/librispeech-alignments;
          men only by default)
A token: dict(src, mode, sex, speaker, word, a, b, phones=[(a, b, ARPAbet)], loc) where loc opens the audio (load()).
    python3 refs.py index            # build data/refs_index.json (word -> tokens)
    python3 refs.py find moon cold   # counts per source / mode
"""
import os, sys, glob, json, io
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
DATA = os.environ.get('SPEAKER_DATA', '/home/claude/data')
INDEX = os.path.join(DATA, 'refs_index.json')
LIBRI = sorted(glob.glob(os.path.join(DATA, 'libri', '*.parquet')))
MEN_NUS = ('ADIZ', 'JLEE', 'JTAN', 'KENN', 'SAMF', 'VKOW', 'ZHIY', 'JOHN', 'MCUR', 'NJAT', 'PMAR', 'SAMS')   # NUS-48E male singers


def _nus(out):
    import human_bench as HB
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*.txt'))):
        name = os.path.basename(f)[:-4]; parts = name.split('_')
        if len(parts) < 3 or parts[1] not in ('sing', 'read'): continue
        spk, mode = parts[0], parts[1]
        wav = os.path.join(HB.NUS_WAV, name + '.wav')
        if not os.path.exists(wav): continue
        seg = [s for s in HB.labels(name)]
        # NUS labels phones only: words are runs between 'sil' / 'sp'; keep phone runs as pseudo-words keyed by phones
        run = []
        for a, b, p in seg + [(0, 0, 'sil')]:
            if p in ('sil', 'sp'):
                if run:
                    key = '/' + ' '.join(q for _, _, q in run)
                    out.setdefault(key, []).append(dict(src='nus', mode='sung' if mode == 'sing' else 'spoken', sex='M' if spk in MEN_NUS else 'F',
                                                        speaker=spk, word=key, a=run[0][0], b=run[-1][1], phones=run, loc=wav))
                run = []
            else:
                run.append((a, b, p))


def _gts(out):
    import gts
    for tg in sorted(glob.glob(os.path.join(gts.ROOT, '*', '*', '*', '*', '*.TextGrid'))):
        T = gts.textgrid(tg); wav = tg[:-9] + '.wav'
        if 'word' not in T or not os.path.exists(wav): continue
        parts = tg.split(os.sep); spk, grp = parts[-5], parts[-3]
        ph = T.get('phone', [])
        for a, b, w in T['word']:
            if not w or w.startswith('<'): continue
            p = [(c, d, q.lower().rstrip('012')) for c, d, q in ph if c >= a - 1e-4 and d <= b + 1e-4 and q]
            out.setdefault(w.lower(), []).append(dict(src='gts', mode='spoken' if 'Speech' in grp else 'sung', sex='M' if 'Tenor' in spk else 'F',
                                                       speaker=spk, word=w.lower(), a=a, b=b, phones=p, loc=wav, group=grp))


def _libri(out):
    import pyarrow.parquet as pq
    for fn in LIBRI:
        pf = pq.ParquetFile(fn)
        for g in range(pf.num_row_groups):
            t = pf.read_row_group(g, columns=['sex', 'id', 'words', 'phonemes']).to_pylist()
            for i, r in enumerate(t):
                ph = [(x['start'], x['end'], x['phoneme'].lower().rstrip('012')) for x in r['phonemes']]
                for w in r['words']:
                    if not w['word'] or w['word'].startswith('<'): continue
                    p = [q for q in ph if q[0] >= w['start'] - 1e-4 and q[1] <= w['end'] + 1e-4]
                    out.setdefault(w['word'].lower(), []).append(dict(src='libri', mode='spoken', sex=r['sex'], speaker=r['id'].split('-')[0],
                                                                       word=w['word'].lower(), a=w['start'], b=w['end'], phones=p,
                                                                       loc='%s|%d|%d|%s' % (os.path.basename(fn), g, i, r['id'])))


def index():
    out = {}
    _nus(out); _gts(out); _libri(out)
    json.dump(out, open(INDEX, 'w')); return out


_I = {}


def find(word, mode=None, sex='M', src=None, max_n=None):
    if 'i' not in _I: _I['i'] = json.load(open(INDEX))
    L = [t for t in _I['i'].get(word.lower(), []) if (mode is None or t['mode'] == mode) and (sex is None or t['sex'] == sex)
         and (src is None or t['src'] == src)]
    return L[:max_n] if max_n else L


def find_phones(phs, mode=None, sex='M'):
    """tokens of NUS pseudo-words / any word whose phone string contains the sequence phs (list of ARPAbet, no stress)"""
    if 'i' not in _I: _I['i'] = json.load(open(INDEX))
    out = []
    for w, L in _I['i'].items():
        for t in L:
            if (mode and t['mode'] != mode) or (sex and t['sex'] != sex): continue
            q = [p for _, _, p in t['phones']]
            for k in range(len(q) - len(phs) + 1):
                if q[k:k + len(phs)] == phs: out.append((t, k)); break
    return out


_PQ = {}


def load(tok, pad=0.15):
    """-> (x float array, sr, t0) covering [a - pad, b + pad]; times in the token stay absolute (t0 = start of x)"""
    if tok['src'] in ('nus', 'gts'):
        import soundfile as sf
        info = sf.info(tok['loc']); sr = info.samplerate
        s0 = max(0, int((tok['a'] - pad) * sr)); s1 = min(info.frames, int((tok['b'] + pad) * sr))
        x, sr = sf.read(tok['loc'], start=s0, stop=s1, always_2d=True); return x.mean(1), sr, s0 / sr
    fn, g, i, _ = tok['loc'].split('|'); key = (fn, int(g))
    if key not in _PQ:
        import pyarrow.parquet as pq
        _PQ.clear(); _PQ[key] = pq.ParquetFile(os.path.join(DATA, 'libri', fn)).read_row_group(int(g), columns=['audio']).to_pylist()
    import soundfile as sf
    x, sr = sf.read(io.BytesIO(_PQ[key][int(i)]['audio']['bytes']), always_2d=True); x = x.mean(1)
    s0 = max(0, int((tok['a'] - pad) * sr)); s1 = min(len(x), int((tok['b'] + pad) * sr))
    return x[s0:s1], sr, s0 / sr


if __name__ == '__main__':
    if sys.argv[1] == 'index':
        I = index(); n = sum(len(v) for v in I.values())
        print(len(I), 'keys,', n, 'tokens')
        import collections
        c = collections.Counter((t['src'], t['mode'], t['sex']) for v in I.values() for t in v); print(dict(c))
    else:
        for w in sys.argv[2:]:
            L = find(w, sex=None); import collections
            print(w, len(L), dict(collections.Counter((t['src'], t['mode'], t['sex']) for t in L)))
