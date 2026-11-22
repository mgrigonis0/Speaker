"""d37: how real singers' loudness follows the words and the phrase. Library sung words (NUS + GTSinger) grouped into
phrases (same recording, gaps < 0.3 s); per vowel: level (dB, rms of its middle half) re the phrase's mean, lexical
stress (CMU: 1 / 2 vs 0), function word or not, position in the phrase (0 = first vowel, 1 = last), pitch re the
phrase's mean (semitones). Least squares: level = a stressed + f function + b pos + c pitch + e.
Ours: the same fit on our suite renders' vowels (plan timing).  python3 d37_phr.py refs M|F ; python3 d37_phr.py ours TAG M|F"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
FUNC = set('a an the of to in on at and or but is was are be i you he she it we they my your his her its our their me him us them '
           'for with as by from that this these those not no so if then than when what who how can will would do does did have has had'.split())


def fit(rows, label):
    X = np.array([[r['st'], r['fn'], r['pos'], r['pitch'], 1.0] for r in rows]); y = np.array([r['lv'] for r in rows])
    k, *_ = np.linalg.lstsq(X, y, rcond=None); res = y - X @ k
    print('%-12s n %4d: stressed %+.1f dB, function word %+.1f dB, phrase start->end %+.1f dB, %+.2f dB / semitone; residual sd %.1f dB (level sd %.1f)'
          % (label, len(rows), k[0], k[1], k[2], k[3], res.std(), y.std()))
    return dict(stress=k[0], func=k[1], pos=k[2], pitch=k[3], resid=res.std(), sd=y.std(), n=len(rows))


def vowel_level(x, sr, a, b, lo, hi):
    m = 0.25 * (b - a); s = x[int((a + m) * sr):int((b - m) * sr)]
    if len(s) < int(0.08 * sr): return None
    f = parselmouth.Sound(s, sr).to_pitch_ac(time_step=0.01, pitch_floor=lo, pitch_ceiling=hi).selected_array['frequency']
    f = f[f > 0]
    if len(f) < 2: return None
    return 10 * np.log10(np.mean(s ** 2) + 1e-20), 12 * np.log2(np.median(f) / 440.0)


def refs_run(sex, nmax=4000):
    import cmudict, refs
    D = cmudict.dict(); idx = json.load(open('/home/claude/data/refs_index.json'))
    toks = [t for key, lst in idx.items() for t in lst if t['mode'] == 'sung' and t['sex'] == sex]
    by = {}
    for t in toks: by.setdefault(t['loc'], []).append(t)
    lo, hi = (70, 600) if sex == 'M' else (120, 1100)
    rows = []; import soundfile as sf
    for loc, ws in by.items():
        ws = sorted({(t['a'], t['word']): t for t in ws}.values(), key=lambda t: t['a'])
        phr = [[ws[0]]]
        for t in ws[1:]:
            (phr[-1].append(t) if t['a'] - phr[-1][-1]['b'] < 0.3 else phr.append([t]))
        try: x, sr = sf.read(loc)
        except Exception: continue
        x = x if x.ndim == 1 else x.mean(1)
        for P in phr:
            V = []
            for t in P:
                w = t['word'].strip('/').lower()
                pr = [p for p in D.get(w, [[]])[0] if p[-1].isdigit()]
                vs = [p for p in t['phones'] if p[2] in VOW]
                if not pr or len(pr) != len(vs): continue
                for (a, b, ph), cp in zip(vs, pr):
                    r = vowel_level(x, sr, a, b, lo, hi)
                    if r: V.append(dict(lv=r[0], pitch=r[1], st=1.0 if cp[-1] in '12' else 0.0, fn=1.0 if w in FUNC else 0.0))
            if len(V) < 4: continue
            mlv = np.mean([v['lv'] for v in V]); mp = np.mean([v['pitch'] for v in V])
            for i, v in enumerate(V):
                v['lv'] -= mlv; v['pitch'] -= mp; v['pos'] = i / (len(V) - 1); rows.append(v)
        if len(rows) >= nmax: break
    return rows


def ours_run(tag, sex):
    os.environ['SUITE_SET'] = '3'
    import cmudict, asr_suite as AS, line_probe as LP, lyrics as LY, score as SC, v2, soundfile as sf
    D = cmudict.dict(); rows = []; lo, hi = (70, 600) if sex == 'M' else (120, 1100)
    J = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'asr', tag + '.json')))['lines']
    for k in J:
        text, notes = AS.SUITE[k]
        x, sr = sf.read(os.path.join(HERE, '..', 'renders', 'asr', tag, k + '.wav'))
        art = SC.build(LY.parse(text, notes), v2.CPS)
        ends = np.cumsum([d for _, d in art['notes']]); vt = art['vowel_targets']
        # one vowel per note: the first vowel target in each note; its span to the next consonant / note end
        ev = sorted([a for k_, ph, a, b, p in art['events']])
        words = [w.lower().strip(".,!?'") for w in text.split()]
        syl = []
        for w in words:
            pr = [p for p in D.get(w, [[]])[0] if p[-1].isdigit()]
            syl += [(w, p) for p in pr]
        st_ = np.r_[0, ends[:-1]]
        if len(syl) != len(st_): continue
        V = []
        for i, (a0, (w, cp)) in enumerate(zip(st_, syl)):
            va = next((t for t, _ in vt if t >= a0 - 1e-6), a0); vb = min([e for e in ev if e > va + 0.02] + [ends[i]])
            r = vowel_level(x, sr, va, vb, lo, hi)
            if r: V.append(dict(lv=r[0], pitch=r[1], st=1.0 if cp[-1] in '12' else 0.0, fn=1.0 if w in FUNC else 0.0))
        if len(V) < 4: continue
        mlv = np.mean([v['lv'] for v in V]); mp = np.mean([v['pitch'] for v in V])
        for i, v in enumerate(V):
            v['lv'] -= mlv; v['pitch'] -= mp; v['pos'] = i / (len(V) - 1); rows.append(v)
    return rows


if __name__ == '__main__':
    if sys.argv[1] == 'refs':
        R = fit(refs_run(sys.argv[2]), 'library ' + sys.argv[2])
        json.dump(R, open(os.path.join(HERE, '..', 'research', 'runs', 'd37', 'phr_refs_%s.json' % sys.argv[2]), 'w'), indent=1)
    else:
        fit(ours_run(sys.argv[2], sys.argv[3]), sys.argv[2])
