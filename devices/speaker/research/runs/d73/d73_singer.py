"""d73: the loud ending and the vibrato, the model against a real singer under one measure.

The singer: GTSinger English EN-Tenor-1 (Zhang et al. 2024; CC BY-NC-SA: statistics only), the "Vibrato" songs'
Control_Group (his natural singing) and Vibrato_Group (asked for vibrato), with their phone and note labels.
The model: lines rendered by voice.sing (the body's defaults), vowels and notes from its own plan.
Pitch: prototype/pitch_ac.py (5 ms). Per vowel:
  level   - RMS dB over its middle 60 %, re the line's / file's median vowel; fitted as
            dB ~ a * semitones re the median note + b * log2(duration) + c * stressed + d * last in the line
  vibrato - on vowels >= 0.6 s: cents re the vowel's median, slow drift removed (a 0.25 s moving mean), peaks and troughs
            -> rate (Hz), extent (half peak-to-trough, cents), period and extent variation (CV), onset (first time the
            swing reaches half its median extent, from the vowel's start)
    python3 d73_singer.py                    (the singer's files under GTS, default /home/claude/data/gtsinger)
"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO)
import numpy as np
from scipy.io import wavfile

GTS = os.environ.get('GTS', '/home/claude/data/gtsinger')
VOW = {'AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'}


def f0_track(y, sr):
    import pitch_ac
    xs, f = pitch_ac.to_pitch(y, sr, 0.005, 70, 600)
    return xs, f


def level_db(y, sr, a, b):
    q = 0.2 * (b - a); s = y[int((a + q) * sr): int((b - q) * sr)]
    return 10 * np.log10(np.mean(s ** 2) + 1e-20) if len(s) > 10 else np.nan


def vib(xs, f, a, b, note):
    """-> dict or None (a vowel of at least 0.6 s with steady voicing)"""
    m = (xs >= a) & (xs <= b)
    t = xs[m]; ff = f[m]
    if b - a < 0.6 or len(ff) < 60 or np.mean(ff > 0) < 0.9: return None
    ok = ff > 0
    c = np.interp(t, t[ok], 1200 * np.log2(ff[ok] / 440.0) + 6900)       # cents (MIDI x 100)
    k = 51                                                               # 0.25 s moving mean: the slow drift
    pad = np.r_[np.full(k // 2, c[0]), c, np.full(k // 2, c[-1])]
    osc = c - np.convolve(pad, np.ones(k) / k, 'valid')
    inner = slice(k // 2, len(osc) - k // 2)
    o = osc[inner]; tt = t[inner]
    ext_i = []; per = []; tpk = []
    pk = [i for i in range(1, len(o) - 1) if (o[i] > o[i - 1] and o[i] >= o[i + 1]) or (o[i] < o[i - 1] and o[i] <= o[i + 1])]
    # keep alternating extrema with a swing of at least 3 cents (noise)
    ex = []
    for i in pk:
        if ex and np.sign(o[i]) == np.sign(o[ex[-1]]):
            if abs(o[i]) > abs(o[ex[-1]]): ex[-1] = i
        else: ex.append(i)
    ex = [i for i in ex if abs(o[i]) >= 1.5]
    if len(ex) < 4: return dict(rate=np.nan, ext=float(np.std(o) * np.sqrt(2)), per_cv=np.nan, ext_cv=np.nan, onset=np.nan, dur=b - a)
    sw = np.array([abs(o[ex[j + 1]] - o[ex[j]]) / 2 for j in range(len(ex) - 1)])
    hp = np.diff(tt[ex])                                                  # half periods
    rate = 1.0 / (2 * np.median(hp))
    med = np.median(sw)
    first = next((j for j in range(len(sw)) if sw[j] >= 0.5 * med), 0)
    return dict(rate=float(rate), ext=float(med), per_cv=float(np.std(2 * hp) / np.mean(2 * hp)),
                ext_cv=float(np.std(sw) / np.mean(sw)), onset=float(tt[ex[first]] - a), dur=b - a, note=note)


def singer(group):
    L, V = [], []
    for jf in sorted(glob.glob(os.path.join(GTS, 'English/EN-Tenor-1/Vibrato/*/%s/*.json' % group))):
        wf = jf[:-5] + '.wav'
        if not os.path.exists(wf): continue
        sr, y = wavfile.read(wf); y = y.astype(float); y = y.mean(1) if y.ndim > 1 else y; y /= np.abs(y).max() + 1e-9
        words = json.load(open(jf))
        rows = []
        for wi, w in enumerate(words):
            for k, ph in enumerate(w['ph']):
                base = ph.rstrip('012')
                if base in VOW and w['note'][min(k, len(w['note']) - 1)] > 0:
                    a, b = w['ph_start'][k], w['ph_end'][k]
                    nxt = words[wi + 1]['word'] if wi + 1 < len(words) else '<SP>'
                    last = nxt in ('<SP>', '<AP>') and k == max(j for j, p in enumerate(w['ph']) if p.rstrip('012') in VOW)
                    rows.append(dict(a=a, b=b, note=w['note'][min(k, len(w['note']) - 1)], stress=1 if ph.endswith('1') else 0,
                                     last=1 if last else 0, vib=w['vibrato'][k] == '1'))
        if len(rows) < 4: continue
        xs, f = f0_track(y, sr)
        for r in rows:
            r['db'] = level_db(y, sr, r['a'], r['b'])
            v = vib(xs, f, r['a'], r['b'], r['note'])
            if v: v['labelled'] = r['vib']; V.append(v)
        med_db = np.nanmedian([r['db'] for r in rows]); med_n = np.median([r['note'] for r in rows])
        for r in rows:
            L.append((r['db'] - med_db, r['note'] - med_n, np.log2(max(r['b'] - r['a'], 0.05)), r['stress'], r['last']))
    return np.array(L), V


def model(lines):
    import cfg, v2, voice, lyrics as LY, score as SC
    L, V = [], []
    for text, notes in lines:
        art = SC.build(LY.parse(text, notes), v2.CPS)
        y, sr, art2, M = voice.sing(text, notes)
        y = np.asarray(y, float); y /= np.abs(y).max() + 1e-9
        vt = art['vowel_targets']
        starts = sorted(set([a for k_, ph, a, b, p in art['events']] + [t for t, v in vt]))
        tot = sum(d for m, d in art['notes'])
        # stress per syllable from the dictionary (the planner's own words)
        st = []
        for w in text.replace(',', ' ').split():
            pr = LY._cmu().get(w.lower().strip(".'!?"), [[]])[0]
            st += [1 if p.endswith('1') else 0 for p in pr if p[-1].isdigit()]
        xs, f = f0_track(y, sr)
        rows = []
        for i, (t0, v) in enumerate(vt):
            t1 = min([s for s in starts if s > t0 + 1e-6] + [tot])
            m = art['notes'][i][0] if i < len(art['notes']) else art['notes'][-1][0]
            rows.append(dict(a=t0, b=t1, note=m, stress=st[i] if i < len(st) else 0, last=1 if i == len(vt) - 1 else 0))
        for r in rows:
            r['db'] = level_db(y, sr, r['a'], r['b'])
            vv = vib(xs, f, r['a'], r['b'], r['note'])
            if vv: V.append(vv)
        med_db = np.nanmedian([r['db'] for r in rows]); med_n = np.median([r['note'] for r in rows])
        for r in rows:
            L.append((r['db'] - med_db, r['note'] - med_n, np.log2(max(r['b'] - r['a'], 0.05)), r['stress'], r['last']))
    return np.array(L), V


def fit(L):
    L = L[np.all(np.isfinite(L), 1)]
    X = np.c_[L[:, 1], L[:, 2], L[:, 3], L[:, 4], np.ones(len(L))]
    c, *_ = np.linalg.lstsq(X, L[:, 0], rcond=None)
    res = L[:, 0] - X @ c
    return dict(n=len(L), db_per_semitone=round(c[0], 2), db_per_doubling_duration=round(c[1], 2),
                db_stressed=round(c[2], 2), db_last=round(c[3], 2), resid_sd=round(float(np.std(res)), 2))


def vsum(V, labelled=None):
    V = [v for v in V if labelled is None or v.get('labelled') == labelled]
    q = lambda k: [round(float(np.nanpercentile([v[k] for v in V], p)), 3) for p in (25, 50, 75)] if V else None
    return dict(n=len(V), rate_hz=q('rate'), extent_c=q('ext'), period_cv=q('per_cv'), extent_cv=q('ext_cv'), onset_s=q('onset'))


LINES = [
    ("dance music christmas party", [(55, 0.4), (50, 0.4), (52, 0.4), (47, 0.4), (48, 0.4), (50, 0.4), (55, 1.2)]),
    ("Give me the moon and the cold night", [(50, 0.5), (52, 0.5), (53, 0.5), (55, 1.5), (53, 0.5), (52, 0.5), (50, 0.5), (48, 1.5)]),
    ("Sweet wine, the long road home is calling", [(50, 0.6), (52, 1.2), (53, 0.4), (55, 0.4), (57, 1.0), (55, 0.4), (53, 0.4), (52, 0.8), (50, 1.6)]),
    ("Yellow birds flew over zero hidden fences", [(45, 0.4), (47, 0.4), (48, 0.8), (50, 0.4), (52, 0.4), (53, 0.4), (52, 0.4), (50, 0.4), (48, 0.4), (47, 0.4), (45, 0.4), (47, 1.4)]),
    ("Row row row your boat gently down the stream", [(48, 0.6), (48, 0.6), (48, 0.4), (50, 0.2), (52, 0.6), (52, 0.4), (50, 0.2), (52, 0.4), (53, 0.2), (55, 1.2)]),
]

if __name__ == '__main__':
    out = {}
    for g in ('Control_Group', 'Vibrato_Group'):
        L, V = singer(g)
        out['singer ' + g] = dict(level=fit(L), vibrato_all=vsum(V), vibrato_labelled=vsum(V, True), vibrato_unlabelled=vsum(V, False))
        print(g, json.dumps(out['singer ' + g]), flush=True)
    os.chdir(PROTO)
    L, V = model(LINES)
    out['model'] = dict(level=fit(L), vibrato_all=vsum(V))
    print('model', json.dumps(out['model']))
    json.dump(out, open(os.path.join(HERE, 'd73_singer.json'), 'w'), indent=1)
