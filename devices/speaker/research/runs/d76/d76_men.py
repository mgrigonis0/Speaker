"""d76: VocalSet men's vibrato (CC BY 4.0), the same measure as d73 (d73_singer.vib: our pitch_ac at 5 ms; cents re the
held note, 0.25 s drift removed; rate, extent = half peak-to-trough, period CV, extent CV, onset).
Held notes: voiced runs where the 0.25 s mean pitch stays on one semitone (within 40 c of it) for >= 0.8 s (a held note, not a
run between notes); onset counted from that span's start. Takes: long_tones, scales, arpeggios, excerpts, technique
'vibrato' (what the singers were asked to sing) and 'straight' (the contrast).
    python3 -I d76_men.py DATA_DIR   -> d76_men.json {singer: {technique: [per-note dicts]}}"""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd73'))
import d73_singer as S

STEP = 0.005; MIN_S = 0.8; HOLD_C = 40.0


def held(xs, f):
    """-> [(a, b)] spans of held notes"""
    v = f > 0; out = []; i = 0; n = len(f)
    while i < n:
        if not v[i]: i += 1; continue
        j = i
        while j < n and v[j]: j += 1
        if (j - i) * STEP >= MIN_S:
            c = 1200 * np.log2(f[i:j] / 440.0); k = 51
            sm = np.convolve(np.r_[np.full(k // 2, c[0]), c, np.full(k // 2, c[-1])], np.ones(k) / k, 'valid')
            q = np.round(sm / 100.0); ok = np.abs(sm - 100 * q) <= HOLD_C
            a = 0; m = j - i
            while a < m:                                   # runs on one semitone, the drift within HOLD_C of it
                if not ok[a]: a += 1; continue
                b = a
                while b < m and ok[b] and q[b] == q[a]: b += 1
                if (b - a) * STEP >= MIN_S: out.append((xs[i + a], xs[i + b - 1]))
                a = b
        i = j
    return out


def notes(x, sr):
    xs, f = S.f0_track(x, sr); out = []
    for a, b in held(xs, f):
        r = S.vib(xs, f, a, b, None)
        if r is not None and np.isfinite(r['rate']): out.append({k: v for k, v in r.items() if k != 'note'})
    return out


if __name__ == '__main__':
    from scipy.io import wavfile
    root = os.path.join(sys.argv[1], 'data_by_singer'); out = {}
    for s in sorted(os.listdir(root), key=lambda q: int(re.sub(r'\D', '', q) or 0)):
        if not s.startswith('male'): continue
        for kind in ('long_tones', 'scales', 'arpeggios', 'excerpts'):
            for tech in ('vibrato', 'straight'):
                d = os.path.join(root, s, kind, tech)
                if not os.path.isdir(d): continue
                for fn in sorted(os.listdir(d)):
                    if not fn.endswith('.wav'): continue
                    sr, x = wavfile.read(os.path.join(d, fn)); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
                    for r in notes(x, sr): out.setdefault(s, {}).setdefault(tech, []).append(dict(r, kind=kind))
        for tech, L in out.get(s, {}).items():
            q = lambda k: np.nanmedian([r[k] for r in L])
            print(s, tech, len(L), 'rate %.2f ext %.0f per_cv %.2f ext_cv %.2f onset %.2f' % (q('rate'), q('ext'), q('per_cv'), q('ext_cv'), q('onset')), flush=True)
    json.dump(out, open(os.path.join(HERE, 'd76_men.json'), 'w'))
