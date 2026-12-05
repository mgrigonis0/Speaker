"""d90: vowels in sung words (female run, step 2). Formants F1-F3 at the middle of each syllable's note (40-70 % of the
note, where the vowel is held) of Row Row Row Your Boat: VocalSet's women 1-9 (straight; Annotated-VocalSet note times;
CC BY 4.0) and ours (the same notes, rendered by d89_bench's phrase rule). Syllable -> vowel: is ih, but ah, gent / mer eh,
stream / dream iy, ly / ri (unstressed), the / a (ax), row / boat ow, your, down aw, life ay.
    python3 -I d90_words.py women              -> women.json {syll: {fK: [F1,F2,F3] median}}
    python3 -I d90_words.py ours TAG           -> TAG.json (renders under this process's environment)"""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd89'))
import d89_bench as B
VS = '/home/claude/data/vocalset/data_by_singer'


def fmt(x, sr, spans, maxf=5500.0):
    import parselmouth
    s = parselmouth.Sound(np.asarray(x, float) / (np.abs(x).max() + 1e-12), float(sr))
    fm = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=maxf, window_length=0.025)
    out = []
    for a, b, w in spans:
        ts = np.arange(a + 0.4 * (b - a), a + 0.7 * (b - a), 0.005)
        F = [[fm.get_value_at_time(j, t) for t in ts] for j in (1, 2, 3)]
        out.append((w, [float(np.nanmedian(f)) if np.isfinite(f).any() else None for f in F]))
    return out


def spans_of(k):
    """the women's note spans (start, end, syllable) as sung, from the annotation"""
    sp = []
    for t0, text, notes in B.phrases(k):
        t = t0; ws = B.sylls(k, t0)
        for (m, d), w in zip(notes, ws): sp.append((t, t + d, w)); t += d
    return sp


def vowel_spans(art, sylls):
    """our vowel spans (target time -> the next consonant), diphthong parts joined; paired with the syllables in order"""
    ev = sorted(e[2] for e in art['events']); T = art['vowel_targets']; end = sum(d for m, d in art['notes']); sp = []
    i = 0
    while i < len(T):
        t, v = T[i]; j = i
        if v[-1:] == '0' and i + 1 < len(T) and T[i + 1][1][:-1] == v[:-1]: j = i + 1
        tn = T[j + 1][0] if j + 1 < len(T) else end
        nxt = [e for e in ev if e > T[j][0] + 1e-3]; b = min([tn] + nxt[:1])
        sp.append((t, b)); i = j + 1
    if len(sp) != len(sylls): return []
    return [(a, b, w) for (a, b), w in zip(sp, sylls)]


def collect(pairs):
    acc = {}
    for k, lst in pairs:
        for w, F in lst:
            if None in F: continue
            acc.setdefault(w, {}).setdefault('f%d' % k, []).append(F)
    return {w: {k: np.median(v, 0).tolist() for k, v in d.items()} for w, d in acc.items()}


if __name__ == '__main__':
    from scipy.io import wavfile
    if sys.argv[1] == 'women':
        pairs = []
        for k in range(1, 10):
            f = glob.glob(os.path.join(VS, 'female%d' % k, 'excerpts', 'straight', '*row*'))[0]
            sr, x = wavfile.read(f); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
            pairs.append((k, fmt(x, sr, spans_of(k))))
        json.dump(collect(pairs), open(os.path.join(HERE, 'women.json'), 'w'), indent=1); print('ok')
    else:
        tag = sys.argv[2]; PROTO = B.PROTO; sys.path.insert(0, PROTO); os.chdir(PROTO)
        import line_probe as LP
        pairs = []
        for k in range(1, 10):
            for t0, text, notes in B.phrases(k):
                y, fs, art = LP.render_ours(text, notes); y = np.nan_to_num(np.asarray(y, float))
                sp = vowel_spans(art, B.sylls(k, t0))
                pairs.append((k, fmt(y, fs, sp)))
        json.dump(collect(pairs), open(os.path.join(HERE, tag + '.json'), 'w'), indent=1); print('ok')
