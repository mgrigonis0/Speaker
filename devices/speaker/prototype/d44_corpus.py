"""d44: one view of every corpus we learn from. utterances(source) yields dicts:
  id, corpus, singer, sex ('M' / 'F'), mode ('sung' | 'speech' | 'sung-<technique>'), load() -> (x float mono, sr),
  phones [(start s, end s, phone)] with ARPAbet in lower case without stress ('sil' for silence / pauses),
  notes [(start, end, midi)] or None.
Sources:
  nus        NUS-48E: 12 singers (6 men), each 4 songs sung + the same lyrics read (hand-labelled phones)
  gt         GTSinger English (EN-Tenor-1 man, EN-Alto-1/2 women): control (plain singing), technique groups
             (breathy, falsetto, mixed voice, pharyngeal, glissando, vibrato) and paired speech (same lyrics spoken)
  libri      LibriSpeech dev/test-clean + train-clean-100 shards with MFA phones (speech; 16 kHz)
  ours:TAG   renders/asr/TAG/*.wav (22 suite lines), phones from today's plan
  lines:TAG  renders/lines/TAG/*.wav (d62_render: the 289 GTSinger phrases sung by our body), phones as planned
  vtl:TAG    renders/vtl/TAG/*.wav, phones from the segment files written with them"""
import os, sys, glob, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = '/home/claude/data'
SIL = {'sil', 'sp', 'spn', '<sp>', '<ap>', 'ap', 'pau', ''}


def norm(p):
    p = p.strip().lower().rstrip('012')
    return 'sil' if p in SIL else p


def _nus():
    sys.path.insert(0, HERE); import atlas as AT
    from scipy.io import wavfile
    for lab in sorted(glob.glob(DATA + '/nus/*_*_*.txt')):
        b = os.path.basename(lab)[:-4]; singer, mode = b.split('_')[0], b.split('_')[1]
        wav = DATA + '/nus_wav/' + b + '.wav'
        if not os.path.exists(wav): continue
        P = [l.split() for l in open(lab) if l.strip()]
        def load(wav=wav):
            sr, x = wavfile.read(wav); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
            return x / 32768.0, sr
        yield dict(id='nus/' + b, corpus='nus', singer=singer, sex='M' if singer in AT.MEN else 'F',
                   mode='sung' if mode == 'sing' else 'speech', load=load,
                   phones=[(float(a), float(c), norm(p)) for a, c, p in P], notes=None)


GT_MODE = {'Control_Group': 'sung', 'Paired_Speech_Group': 'speech', 'Breathy_Group': 'sung-breathy',
           'Falsetto_Group': 'sung-falsetto', 'Mixed_Voice_Group': 'sung-mixed', 'Pharyngeal_Group': 'sung-pharyngeal',
           'Glissando_Group': 'sung-glissando', 'Vibrato_Group': 'sung-vibrato'}


def _gt(sex=None):
    import soundfile as sf
    for js in sorted(glob.glob(DATA + '/gtsinger/English/*/*/*/*/*.json')):
        parts = js.split('/'); singer, tech, song, grp = parts[-5], parts[-4], parts[-3], parts[-2]
        sx = 'M' if 'Tenor' in singer or 'Bass' in singer or 'Baritone' in singer else 'F'
        if sex and sx != sex: continue
        wav = js[:-5] + '.wav'
        if not os.path.exists(wav) or grp not in GT_MODE: continue
        try: W = json.load(open(js))
        except Exception: continue
        ph, nt = [], []
        for w in W:
            for p, a, b in zip(w.get('ph', []), w.get('ph_start', []), w.get('ph_end', [])): ph.append((float(a), float(b), norm(p)))
            for m, a, b in zip(w.get('note', []), w.get('note_start', []), w.get('note_end', [])):
                if m and m > 0: nt.append((float(a), float(b), float(m)))
        def load(wav=wav):
            x, sr = sf.read(wav, dtype='float64'); x = x.mean(1) if x.ndim > 1 else x
            return x, sr
        yield dict(id='gt/%s/%s/%s/%s/%s' % (singer, tech, song, grp, os.path.basename(wav)[:-4]), corpus='gt', singer=singer,
                   sex=sx, mode=GT_MODE[grp], load=load, phones=ph, notes=nt if GT_MODE[grp] != 'speech' else None)


def _libri(sex='M', limit=3000):
    import pyarrow.parquet as pq, soundfile as sf, io
    n = 0
    for fn in sorted(glob.glob(DATA + '/libri/*.parquet')):
        f = pq.ParquetFile(fn)
        for rg in range(f.num_row_groups):
            for r in f.read_row_group(rg).to_pylist():
                if sex and r['sex'] != sex: continue
                ph = [(float(q['start']), float(q['end']), norm(q['phoneme'])) for q in r['phonemes']]
                ab = r['audio']['bytes']
                def load(ab=ab):
                    x, sr = sf.read(io.BytesIO(ab), dtype='float64'); return x, sr
                yield dict(id='libri/' + r['id'], corpus='libri', singer=r['id'].split('-')[0], sex=r['sex'], mode='speech',
                           load=load, phones=ph, notes=None)
                n += 1
                if n >= limit: return


def _ours(tag):
    os.environ.setdefault('SUITE_SET', '3'); sys.path.insert(0, HERE)
    import lyrics as LY, score as SC, asr_suite as S
    from scipy.io import wavfile
    for fn in sorted(glob.glob(HERE + '/../renders/asr/%s/*.wav' % tag)):
        k = os.path.basename(fn)[:-4]
        if k not in S.SUITE: continue
        T_, N_ = S.SUITE[k]
        notes, vt, ev, Tend = SC.timeline(LY.parse(T_, N_))
        yield dict(id='ours/%s/%s' % (tag, k), corpus='ours', singer=tag, sex='M', mode='sung',
                   load=(lambda fn=fn: (lambda r: (r[1].astype(float) / 32768.0, r[0]))(wavfile.read(fn))),
                   phones=plan_phones(vt, ev, Tend), notes=plan_notes(notes))


def _lines(tag):
    from scipy.io import wavfile
    for fn in sorted(glob.glob(HERE + '/../renders/lines/%s/*.wav' % tag)):
        j = fn[:-4] + '.json'
        if not os.path.exists(j): continue
        m = json.load(open(j))
        yield dict(id='lines/%s/%s' % (tag, os.path.basename(fn)[:-4]), corpus='ours', singer=tag, sex='M', mode='sung',
                   load=(lambda fn=fn: (lambda r: (r[1].astype(float) / 32768.0, r[0]))(wavfile.read(fn))),
                   phones=[tuple(p) for p in m['phones']], text=m['text'], src=m['src'])


def plan_notes(notes):
    """timeline's notes are (midi, duration, first vowel), back to back from 0 (the first carries the lead-in)."""
    out = []; t = 0.0
    for m, d, v in notes:
        out.append((t, t + float(d), float(m))); t += float(d)
    return out


def plan_phones(vt, ev, Tend):
    """Phones from the plan: consonant events as they are; each vowel from its target time to the next event (or the
    next vowel target), diphthong halves merged by their base vowel."""
    ev = sorted(ev, key=lambda e: e[2]); ph = []
    for e in ev: ph.append((float(e[2]), float(e[3]), norm(e[1])))
    vs = sorted(vt, key=lambda q: q[0]); i = 0
    while i < len(vs):
        tv, v = vs[i]; base = ''.join(c for c in v if c.isalpha())[:2]
        j = i + 1
        while j < len(vs) and ''.join(c for c in vs[j][1] if c.isalpha())[:2] == base and not any(tv < e[2] < vs[j][0] for e in ev): j += 1
        nxt = min([e[2] for e in ev if e[2] > tv + 0.01] + [vs[j][0] if j < len(vs) else Tend, Tend])
        ph.append((float(tv), float(nxt), {'ii': 'iy', 'uu': 'uw'}.get(base, base))); i = j
    ph.sort(); out = []; t = 0.0
    for a, b, p in ph:
        if a > t + 0.03: out.append((t, a, 'sil'))
        out.append((a, b, p)); t = max(t, b)
    return out


def _vtl(tag):
    from scipy.io import wavfile
    for fn in sorted(glob.glob(HERE + '/../renders/vtl/%s/*.wav' % tag)):
        js = fn[:-4] + '.json'
        if not os.path.exists(js): continue
        M = json.load(open(js))
        yield dict(id='vtl/%s/%s' % (tag, os.path.basename(fn)[:-4]), corpus='vtl', singer='vtl-' + tag, sex='M', mode='sung',
                   load=(lambda fn=fn: (lambda r: (r[1].astype(float) / 32768.0, r[0]))(wavfile.read(fn))),
                   phones=[tuple(p) for p in M['phones']], notes=[tuple(n) for n in M.get('notes', [])] or None)


VS_V = {'a': 'aa', 'e': 'eh', 'i': 'iy', 'o': 'ow', 'u': 'uw'}


def _vocalset(sex='M'):
    """VocalSet (Wilkins et al. 2018): 11 men, 9 women; long tones, arpeggios, scales on one vowel each (a e i o u),
    techniques in the path. No phone labels: one vowel spans the voiced part (energy > -35 dB re the loudest 50 ms)."""
    import soundfile as sf
    for wav in sorted(glob.glob(DATA + '/vocalset/FULL/*/*/*/*.wav')):
        parts = wav.split('/'); singer, kind, tech = parts[-4], parts[-3], parts[-2]
        sx = 'M' if singer.startswith('male') else 'F'
        if sex and sx != sex: continue
        b = os.path.basename(wav)[:-4]; v = b.split('_')[-1]
        if kind not in ('long_tones', 'arpeggios', 'scales') or v not in VS_V: continue
        def load(wav=wav):
            x, sr = sf.read(wav, dtype='float64'); x = x.mean(1) if x.ndim > 1 else x
            return x, sr
        try:
            x, sr = load(); w = int(0.05 * sr); e = np.convolve(x * x, np.ones(w) / w, mode='same')
            on = np.where(10 * np.log10(e + 1e-20) > 10 * np.log10(e.max()) - 35)[0]
            a, c = on[0] / sr, on[-1] / sr; T = len(x) / sr
        except Exception: continue
        yield dict(id='vocalset/%s/%s/%s/%s' % (singer, kind, tech, b), corpus='vocalset', singer=singer, sex=sx,
                   mode='sung-%s-%s' % (kind, tech), load=load, phones=[(0.0, a, 'sil'), (a, c, VS_V[v]), (c, T, 'sil')], notes=None)


def utterances(src, sex='M', **kw):
    if src == 'nus': yield from (u for u in _nus() if not sex or u['sex'] == sex)
    elif src == 'gt': yield from _gt(sex)
    elif src == 'libri': yield from _libri(sex, **kw)
    elif src == 'vocalset': yield from _vocalset(sex)
    elif src.startswith('ours:'): yield from _ours(src[5:])
    elif src.startswith('lines:'): yield from _lines(src[6:])
    elif src.startswith('vtl:'): yield from _vtl(src[4:])
    else: raise ValueError(src)


if __name__ == '__main__':
    from collections import Counter
    for src in sys.argv[1:]:
        c = Counter(); nph = 0; dur = 0.0
        for u in utterances(src):
            c[(u['singer'], u['mode'])] += 1; nph += len(u['phones']); dur += u['phones'][-1][1] if u['phones'] else 0
        print(src, 'utterances', sum(c.values()), 'phones', nph, 'hours %.2f' % (dur / 3600))
        for k, v in sorted(c.items()): print('   ', k, v)
