"""d77: the sung r and y in VocalSet's "Row row row your boat" (CC BY 4.0; 11 men, 9 women, straight + vibrato), and
ours singing the same lines (d75_model), through one measurement.

Notes: each take aligned to the score by d75_lines (DTW on the pitch). Formants: Burg (Praat via parselmouth, research
only), 5 ms, 5 formants below 5000 Hz (men) / 5500 Hz (women).
  r (row x3 word-initial, ri x4 between vowels, stream, dream): F3 over [note start - 80 ms, start + 35 % of the note]
    -> r_min (its 10th percentile); the vowel's F3 = median over the note's 60-95 %; depth = r_min / vowel F3; width =
    time F3 stays under half-way between them, over [start - 80 ms, start + 50 %], ms.
  y (your): F2's highest in the note's first 40 % (the y), the vowel's F2 = median over 70-95 %; arrival = ms from the
    y's peak until F2 has come 80 % of the way.
    python3 -I d77_row.py singers DATA_DIR   -> d77_singers.json
    python3 -I d77_row.py model ['K=V,...']   -> printed (ours, the man)"""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'd75')); sys.path.insert(0, os.path.join(HERE, '..', 'd74'))
import d75_lines as L
R_NOTES = {'row1': 0, 'row2': 1, 'row3': 2, 'stream': 9, 'ri1': 11, 'ri2': 14, 'ri3': 17, 'ri4': 20, 'dream': 26}
Y_NOTE = 3


def tracks(x, sr, fmax):
    import parselmouth
    fm = parselmouth.Sound(np.asarray(x, float) / (np.abs(x).max() + 1e-12), float(sr)).to_formant_burg(
        time_step=0.005, max_number_of_formants=5, maximum_formant=fmax)
    ts = np.array(fm.ts()); F = np.array([[fm.get_value_at_time(k, t) for k in (2, 3)] for t in ts])
    return ts, F


def measure(x, sr, seg, fmax):
    """seg: [(t0, t1)] per Row note (None if not found) -> {case: dict}"""
    ts, F = tracks(x, sr, fmax); out = {}
    win = lambda a, b, j: F[(ts >= a) & (ts <= b), j]
    for name, k in R_NOTES.items():
        if k >= len(seg) or seg[k] is None: continue
        t0, t1 = seg[k]; d = t1 - t0
        r = win(t0 - 0.08, t0 + 0.35 * d, 1); r = r[np.isfinite(r)]; v = win(t0 + 0.6 * d, t0 + 0.95 * d, 1); v = v[np.isfinite(v)]
        if len(r) < 5 or len(v) < 5: continue
        rmin = float(np.percentile(r, 10)); v3 = float(np.median(v))
        w = win(t0 - 0.08, t0 + 0.5 * d, 1); half = 0.5 * (rmin + v3)
        out[name] = dict(r_min=rmin, v_f3=v3, depth=rmin / v3, width_ms=float(5 * np.sum(w < half)), dur=d)
    if Y_NOTE < len(seg) and seg[Y_NOTE] is not None:
        t0, t1 = seg[Y_NOTE]; d = t1 - t0
        m = (ts >= t0 - 0.03) & (ts <= t1); tt = ts[m]; f2 = F[m, 0]; ok = np.isfinite(f2); tt, f2 = tt[ok], f2[ok]
        if len(f2) > 10:
            first = tt <= t0 + 0.4 * d; vv = f2[tt >= t0 + 0.7 * d]
            if first.sum() >= 3 and len(vv) >= 3:
                i = int(np.argmax(np.where(first, f2, -1))); y2 = float(f2[i]); v2 = float(np.median(vv))
                goal = y2 - 0.8 * (y2 - v2); later = np.where((np.arange(len(f2)) > i) & (f2 <= goal))[0]
                out['y'] = dict(y_f2=y2, v_f2=v2, arrival_ms=float(1000 * (tt[later[0]] - tt[i])) if len(later) else np.nan, dur=d)
    return out


def singers(root):
    from scipy.io import wavfile
    res = {}
    for s in sorted(os.listdir(os.path.join(root, 'data_by_singer'))):
        sex = 'w' if s.startswith('female') else 'm'
        for style in ('straight', 'vibrato'):
            d = os.path.join(root, 'data_by_singer', s, 'excerpts', style)
            if not os.path.isdir(d): continue
            for f in sorted(os.listdir(d)):
                if '_row_' not in f: continue
                sr, x = wavfile.read(os.path.join(d, f)); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
                t, m = L.contour(x, sr); al = L.align(t, m, L.ROW)
                if al is None: continue
                seg, sm = al
                seg = [(sg[0], seg[k + 1][0] if k + 1 < len(seg) and seg[k + 1] else sg[1]) if sg else None for k, sg in enumerate(seg)]
                res.setdefault(s, {'sex': sex, 'takes': []})['takes'].append(dict(style=style, m=measure(x, sr, seg, 5000 if sex == 'm' else 5500)))
        if s in res: print(s, len(res[s]['takes']), flush=True)
    return res


def model(p=None):
    import d74_model as M, d75_model as MM
    if p: M.set_params(p)
    out = []; k0 = 0
    for line in MM.lines_of(L.ROW):
        notes = [(m + MM.SHIFT, b) for m, b, s, l in line]
        os.chdir(M.PROTO)
        try:
            y, sr, art, _ = M.voice.sing(MM.words('row', line, k0), notes)
        finally:
            os.chdir(M.cwd)
        ed = np.r_[0.0, np.cumsum([d for m, d in art['notes']])]; vts = [t for t, v in art['vowel_targets']]
        # the note as the singers' alignment sees it: from the pitch change (the plan's note boundary) to the next
        seg = [(ed[i], ed[i + 1]) for i in range(len(line))]
        seg = [None] * k0 + seg + [None] * (len(L.ROW) - k0 - len(line))
        out.append(measure(np.asarray(y, float), sr, seg, 5000)); k0 += len(line)
    merged = {}
    for o in out: merged.update(o)
    return merged


if __name__ == '__main__':
    if sys.argv[1] == 'singers':
        json.dump(singers(sys.argv[2]), open(os.path.join(HERE, 'd77_singers.json'), 'w'), indent=0)
    else:
        p = {k: float(v) for k, v in (kv.split('=') for kv in sys.argv[2].split(','))} if len(sys.argv) > 2 else None
        print(json.dumps({k: {a: round(b, 3) for a, b in v.items()} for k, v in model(p).items()}))
