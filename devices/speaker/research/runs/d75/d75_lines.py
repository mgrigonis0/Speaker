"""d75: how loud each sung note is within a line, VocalSet men's excerpts vs ours (training stage 2, line dynamics).

The three excerpts the singers sang from (DataSetVocalises.pdf, crotchet = 60): "Row row row your boat" (English),
"Dona nobis pacem", "Caro mio ben". Each take is aligned to its score by DTW on the pitch contour (the score's
semitones, transposed by the take's median, stretched in time; repeated pitches split by the score's durations), then
per note: level (dB, RMS of the note's middle 60 %), semitones re the take's median, log2 of its sung duration, lexical
stress (Row only: the other two are not English), last note of a line. Per take, dB re the take's median note.
Per singer one least-squares fit:  dB ~ semitones + log2 dur + last  (+ stress on Row)  (+ one offset per song).
    python3 -I d75_lines.py men DATA_DIR      -> d75_men.json  (per singer: notes, coefficients)
    (ours: d75_model.py, the same functions on our renders)
"""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))

# (midi, beats, stress or None, last in line)
ROW = [(60, 1, 1, 0), (60, 1, 1, 0), (60, .75, 1, 0), (62, .25, 0, 0), (64, 1, 1, 1),
       (64, .75, 1, 0), (62, .25, 0, 0), (64, .75, 1, 0), (65, .25, 0, 0), (67, 2, 1, 1)] + \
      [(m, 1 / 3., s, 0) for m in (72, 67, 64, 60) for s in (1, 0, 0)][:-1] + [(60, 1 / 3., 0, 1)] + \
      [(67, .75, 1, 0), (65, .25, 0, 0), (64, .75, 0, 0), (62, .25, 0, 0), (60, 2, 1, 1)]
ROW_TEXT = "row row row your boat / gent-ly down the stream / mer-ri-ly mer-ri-ly mer-ri-ly mer-ri-ly / life is but a dream"
DONA = [(65, .5, None, 0), (60, .5, None, 0), (69, 2, None, 0), (67, .5, None, 0), (60, .5, None, 0), (70, 2, None, 0),
        (69, 1, None, 0), (67, 1, None, 0), (65, 1, None, 0), (65, 1, None, 0), (64, 1, None, 1),
        (74, 1, None, 0), (72, .5, None, 0), (70, .5, None, 0), (69, .5, None, 0), (67, .5, None, 0),
        (72, 1.5, None, 0), (70, .5, None, 0), (69, 1, None, 0), (69, .5, None, 0), (67, .5, None, 0), (65, 1, None, 0),
        (64, 1, None, 0), (65, 2, None, 1)]
_C1 = [(74, 1, None, 0), (73, .75, None, 0), (71, .25, None, 0), (69, 2, None, 1),
       (71, 1, None, 0), (69, .75, None, 0), (67, .25, None, 0), (66, 2, None, 1)]
CARO = _C1 + [(67, 1, None, 0), (66, .5, None, 0), (64, .5, None, 0), (69, 2, None, 1),
              (62, 1, None, 0), (61, .5, None, 0), (62, .5, None, 0), (66, 1, None, 0), (64, 1, None, 1)] + _C1 + \
       [(67, 1, None, 0), (66, .5, None, 0), (64, .5, None, 0), (69, .5, None, 0), (74, .5, None, 0), (62, .5, None, 0),
        (67, .5, None, 0), (66, 1, None, 0), (64, .75, None, 0), (62, .25, None, 0), (62, 2, None, 1)]
SCORES = {'row': ROW, 'dona': DONA, 'caro': CARO}
STEP = 0.01


def _dtw(C):
    from numba import njit
    global _DTWJ
    if '_DTWJ' not in globals():
        @njit(cache=False)
        def run(C):
            n = C.shape[0]; D = np.full((n + 1, n + 1), np.inf); D[0, 0] = 0.0; w = n // 3
            for i in range(1, n + 1):
                for j in range(max(1, i - w), min(n, i + w) + 1):
                    D[i, j] = C[i - 1, j - 1] + min(D[i - 1, j - 1], min(D[i - 1, j] + 0.2, D[i, j - 1] + 0.2))
            i = n; j = n; P = np.zeros((2 * n + 2, 2), np.int64); k = 0
            while i > 0 and j > 0:
                P[k, 0] = i - 1; P[k, 1] = j - 1; k += 1
                a = D[i - 1, j - 1]; b = D[i - 1, j] + 0.2; c = D[i, j - 1] + 0.2
                if a <= b and a <= c: i -= 1; j -= 1
                elif b <= c: i -= 1
                else: j -= 1
            return P[:k]
        _DTWJ = run
    return [tuple(r) for r in _DTWJ(np.ascontiguousarray(C))]


def contour(x, sr):
    import parselmouth
    s = parselmouth.Sound(np.asarray(x, float) / (np.abs(x).max() + 1e-12), float(sr))
    p = s.to_pitch_ac(time_step=STEP, pitch_floor=60.0, pitch_ceiling=700.0)
    f = p.selected_array['frequency']; t = p.xs()
    with np.errstate(divide='ignore', invalid='ignore'):
        m = np.where(f > 0, 69 + 12 * np.log2(f / 440.0), np.nan)
    return t, m


def align(t, m, score):
    """DTW of the voiced contour to the score's step contour (time-stretched); -> note boundaries in seconds"""
    v = np.where(np.isfinite(m))[0]
    if len(v) < 20: return None
    a, b = v[0], v[-1] + 1; mm = m[a:b]
    sm = np.array([n[0] for n in score], float); sm += np.nanmedian(mm) - np.median(sm)
    sm += np.round(np.nanmedian(mm - np.interp(np.linspace(0, 1, len(mm)), np.linspace(0, 1, len(sm)), sm)))  # octave / key
    beats = np.array([n[1] for n in score], float); n_fr = len(mm)
    cuts = np.r_[0, np.cumsum(beats)] / beats.sum() * n_fr
    S = np.zeros(n_fr); idx = np.zeros(n_fr, int)
    for k in range(len(score)):
        lo, hi = int(round(cuts[k])), int(round(cuts[k + 1])); S[lo:hi] = sm[k]; idx[lo:hi] = k
    # DTW: rows = take frames, cols = score frames
    C = np.abs(np.nan_to_num(mm[:, None] - S[None, :], nan=0.0)); C[~np.isfinite(mm), :] = 0.3
    C = np.minimum(C, 3.0)
    path = _dtw(C)
    path = path[::-1]; first = {}
    for ii, jj in path:
        first.setdefault(idx[jj], ii)
    st = [first.get(k, np.nan) for k in range(len(score))] + [n_fr]
    return [(t[a] + STEP * st[k], t[a] + STEP * st[k + 1]) if np.isfinite(st[k]) else None for k in range(len(score))], sm


def notes_of(x, sr, score):
    t, m = contour(x, sr); al = align(t, m, score)
    if al is None: return []
    seg, sm = al; out = []
    for k, (sg, nt) in enumerate(zip(seg, score)):
        if sg is None: continue
        t0, t1 = sg
        if k + 1 < len(seg) and seg[k + 1] is not None: t1 = seg[k + 1][0]
        if t1 - t0 < 0.08: continue
        q = 0.2 * (t1 - t0); s = x[int((t0 + q) * sr): int((t1 - q) * sr)]
        if len(s) < 10: continue
        mid = m[(np.arange(len(m)) * STEP + t[0] >= t0 + q) & (np.arange(len(m)) * STEP + t[0] < t1 - q)]
        if np.isfinite(mid).sum() < 3 or abs(np.nanmedian(mid) - sm[k]) > 1.5: continue      # the note it should be
        out.append(dict(k=k, db=float(10 * np.log10(np.mean(np.asarray(s, float) ** 2) + 1e-20)), st=float(sm[k]),
                        dur=float(t1 - t0), stress=nt[2], last=nt[3]))
    if out:
        md = np.median([o['db'] for o in out]); ms = np.median([o['st'] for o in out])
        for o in out: o['db'] -= md; o['st'] -= ms
    return out


def fit(rows, songs):
    """least squares; -> {'st', 'ldur', 'last', ('stress')}; rows carry 'song'"""
    use_stress = all(r['stress'] is not None for r in rows)
    X = []; y = []
    for r in rows:
        f = [r['st'], np.log2(r['dur']), r['last']] + ([r['stress']] if use_stress else []) + [1.0 * (r['song'] == s) for s in songs]
        X.append(f); y.append(r['db'])
    X = np.array(X); y = np.array(y); keep = X.std(0) > 0; keep[3 + use_stress:] = True
    b = np.linalg.lstsq(X[:, keep], y, rcond=None)[0]; full = np.zeros(X.shape[1]); full[keep] = b
    names = ['st', 'ldur', 'last'] + (['stress'] if use_stress else [])
    return {n: float(full[i]) for i, n in enumerate(names)}


if __name__ == '__main__':
    if sys.argv[1] == 'men':
        from scipy.io import wavfile
        root = os.path.join(sys.argv[2], 'data_by_singer'); out = {}
        for s in sorted(os.listdir(root), key=lambda q: int(re.sub(r'\D', '', q) or 0)):
            if not s.startswith('male'): continue
            rows = []
            for style in ('straight', 'vibrato'):
                d = os.path.join(root, s, 'excerpts', style)
                if not os.path.isdir(d): continue
                for f in sorted(os.listdir(d)):
                    song = f.split('_')[1]
                    if song not in SCORES: continue
                    sr, x = wavfile.read(os.path.join(d, f)); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
                    for r in notes_of(x, sr, SCORES[song]): rows.append(dict(r, song=song, style=style))
            if not rows: continue
            co = fit(rows, sorted(SCORES)); co_row = fit([r for r in rows if r['song'] == 'row'], ['row'])
            out[s] = {'all': co, 'row': co_row, 'n': len(rows), 'rows': rows}
            print(s, len(rows), {k: round(v, 2) for k, v in co.items()}, 'row', {k: round(v, 2) for k, v in co_row.items()}, flush=True)
        json.dump(out, open(os.path.join(HERE, 'd75_men.json'), 'w'))
