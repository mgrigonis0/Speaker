"""D27: the word bench. Each word sung alone on one note (D3, 0.9 s) by us, against the same word from the library's
men: spoken (LibriSpeech, MFA phones; up to 15 tokens) and sung (GTSinger / NUS where the word exists). Per phone:
  vowels       F1 F2 at 25 / 50 / 75 % of the vowel
  m n ng l r w y (and er)  F1 F2 F3 at the phone's middle, level re the word's loudest vowel frame
  fricatives   spectral centroid 1-7.5 kHz, level re the vowel (0.3-11 kHz)
Gap = mean |semitones| over formants (+ centroid), + |dB| / 3 for levels. Ranked table to runs/d27/bench_TAG.md.
  python3 d27_bench.py refs          (once: the men's medians, cached)
  [switches] python3 d27_bench.py TAG
"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd27'); REN = os.path.join(HERE, '..', 'renders', 'd27')
WORDS = ('home sweet boat cold wine road walk moon night light day see go love time heart dream sky star rain fire sun '
         'way stay mine know think sing song change world voice still feel girl blue free the gently down stream').split()
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw', 'ax'}
SON = {'m', 'n', 'ng', 'l', 'r', 'w', 'y'}
FRI = {'s', 'z', 'sh', 'zh', 'f', 'v', 'th', 'dh', 'hh'}
CONS = SON | FRI | {'p', 'b', 't', 'd', 'k', 'g', 'ch', 'jh'}


def feats(x, sr, phones):
    """phones [(a, b, ph)] in x's time -> {i: feature vector}"""
    s = parselmouth.Sound(np.asarray(x, float), sr)
    F = s.to_formant_burg(time_step=0.003, max_number_of_formants=5, maximum_formant=5000)
    I = s.to_intensity(minimum_pitch=75, time_step=0.003)
    va = [(a, b) for a, b, p in phones if p in VOW]
    if not va: return {}
    ivm = max(I.get_value(t) or -1e9 for a, b in va for t in np.linspace(a + 0.2 * (b - a), b - 0.2 * (b - a), 7))
    out = {}
    for i, (a, b, p) in enumerate(phones):
        if b - a < 0.02: continue
        if p in VOW:
            v = [F.get_value_at_time(k, a + q * (b - a)) for q in (0.25, 0.5, 0.75) for k in (1, 2)]
        elif p in SON:
            m = (a + b) / 2; v = [F.get_value_at_time(k, m) for k in (1, 2, 3)] + [(I.get_value(m) or np.nan) - ivm]
        elif p in FRI:
            seg = np.asarray(x[int((a + 0.25 * (b - a)) * sr):int((b - 0.25 * (b - a)) * sr)], float)
            if len(seg) < 64: continue
            S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / sr)
            band = (f > 1000) & (f < 7500)      # 7.5 kHz: LibriSpeech is 16 kHz
            cen = float(np.sum(S[band] * f[band]) / np.sum(S[band]))
            v = [cen, (I.get_value((a + b) / 2) or np.nan) - ivm]
        else:
            continue
        out[i] = [float(q) if q is not None else np.nan for q in v]
    return out


def refs_build():
    import refs
    R = {}
    for w in WORDS:
        for mode in ('spoken', 'sung'):
            toks = refs.find(w, mode=mode)[:15]; acc = {}; seq = None
            for tok in toks:
                ph = [p[2] for p in tok['phones']]
                if seq is None: seq = ph
                if ph != seq: continue
                try: x, sr, t0 = refs.load(tok, pad=0.1)
                except Exception: continue
                if np.ndim(x) > 1: x = np.mean(x, 1)
                fe = feats(x, sr, [(a - t0, b - t0, p) for a, b, p in tok['phones']])
                for i, v in fe.items(): acc.setdefault(i, []).append(v)
            if acc:
                R['%s|%s' % (w, mode)] = dict(seq=seq, n=len(toks), med={str(i): np.nanmedian(np.array(v), 0).tolist() for i, v in acc.items()})
        print(w, [k for k in R if k.startswith(w + '|')], flush=True)
    json.dump(R, open(os.path.join(OUT, 'refs.json'), 'w'))


def notes_for(word):
    import lyrics as LY
    for n in (1, 2, 3):
        N = [(50, 0.9 / n if n == 1 else 0.6)] * n
        try: LY.parse(word, N); return N
        except ValueError: pass


def our_phones(word, art):
    """our phone segmentation: consonant events in order, vowels in the gaps; ph names as the library's"""
    import lyrics as LY
    syl = LY.parse(word, notes_for(word))
    seq = []
    for m, d, on, nu, co in syl:
        for p in on + nu + co:
            p = p.lower().rstrip('012')
            seq += {'ch': ['t', 'sh'], 'jh': ['d', 'zh']}.get(p, [p])
    ev = sorted([(a, b, p.lower()) for k, p, a, b, *_ in art['events']], key=lambda e: e[0])
    ev = [e for e in ev if e[2] != 'r' or e[1] > e[0] or True]
    cons = [p for p in seq if p not in VOW]
    if len(cons) != len(ev): return None, seq
    out = []; ci = 0; t = 0.0; end = art['dur'] if 'dur' in art else None
    for j, p in enumerate(seq):
        if p in VOW:
            a = ev[ci - 1][1] if ci else max(0.0, (ev[0][0] if ev else 0.0) - 0.3)
            b = ev[ci][0] if ci < len(ev) else a + 0.6
            out.append((a, b, p))
        else:
            a, b, q = ev[ci]; ci += 1
            if b - a < 0.03: a, b = a - 0.015, b + 0.015      # zero-hold r etc.: the phone around its target
            out.append((a, b, p))
    return out, seq


def ours(tag):
    import line_probe as LP
    from scipy.io import wavfile
    R = json.load(open(os.path.join(OUT, 'refs.json'))); rows = []; fl = []
    for w in WORDS:
        fn = os.path.join(REN, '%s_%s.wav' % (w, tag))
        if os.environ.get('D27_REUSE') and os.path.exists(fn):
            import score as SC, lyrics as LY, v2
            art = SC.build(LY.parse(w, notes_for(w)), v2.CPS); sr, x = wavfile.read(fn); x = x.astype(float)
        else:
            y, fs, art = LP.render_ours(w, notes_for(w)); x = np.asarray(y, float); sr = int(fs)
        if not os.environ.get('D27_REUSE'): wavfile.write(os.path.join(REN, '%s_%s.wav' % (w, tag)), sr, (x / np.abs(x).max() * 0.89 * 32767).astype(np.int16))
        ph, seq = our_phones(w, art)
        if ph is None: print('skip', w, seq); continue
        fo = feats(x, sr, ph)
        for mode in ('spoken', 'sung'):
            r = R.get('%s|%s' % (w, mode))
            if not r or r['seq'] != seq: continue
            for i, v in fo.items():
                m = r['med'].get(str(i))
                if m is None: continue
                p = seq[i]; v = np.array(v); m = np.array(m)
                if p in VOW: fr, lv = slice(0, 6), None
                elif p in SON: fr, lv = slice(0, 3), 3
                else: fr, lv = slice(0, 1), 1
                st = 12 * np.abs(np.log2(v[fr] / m[fr])); g = np.nanmean(st)
                if lv is not None and np.isfinite(v[lv] - m[lv]): g = (g * (st.size) + abs(v[lv] - m[lv]) / 3) / (st.size + 1)
                rows.append(dict(word=w, mode=mode, i=i, ph=p, gap=float(g), ours=np.round(v, 1).tolist(), men=np.round(m, 1).tolist()))
        print(w, 'done', flush=True)
    rows.sort(key=lambda r: -r['gap'])
    json.dump(rows, open(os.path.join(OUT, 'bench_%s.json' % tag), 'w'), indent=0)
    by = {}
    for r in rows: by.setdefault(r['ph'], []).append(r['gap'])
    with open(os.path.join(OUT, 'bench_%s.md' % tag), 'w') as f:
        f.write('# word bench %s\n\nmean gap by phone (st / dB/3):\n\n' % tag)
        for p, g in sorted(by.items(), key=lambda kv: -np.mean(kv[1])): f.write('- %s %.2f (n %d)\n' % (p, np.mean(g), len(g)))
        f.write('\nworst 40 (vowel: F1 F2 at 25/50/75 %; sonorant: F1 F2 F3 level; fricative: centroid level):\n\n')
        for r in rows[:40]: f.write('- %(word)s %(mode)s %(ph)s #%(i)d gap %(gap).2f  ours %(ours)s  men %(men)s\n' % r)
    print('overall mean gap %.2f' % np.mean([r['gap'] for r in rows]))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); os.makedirs(REN, exist_ok=True)
    refs_build() if sys.argv[1] == 'refs' else ours(sys.argv[1])
