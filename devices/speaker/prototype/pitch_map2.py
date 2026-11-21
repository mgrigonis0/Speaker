"""3b-2 (plan revision 2): the body's own pitch map, F0 = g(Q, lung pressure, F1 of the vowel), measured on held vowels.

    V2_BODY=male|female python3 pitch_map2.py build      -> renders/pitch_map_<body>.json  (~4 min, 2 cores)

v2 commands pitch with a tension factor Q (= f0 command / F0_Q1). The map is measured on the model (number kind: measured,
no fit): five vowels spanning F1, four pressures, eleven Q. A point counts only when it voices (pitch found on >= 50 % of
frames, level within 10 dB of its row's loudest) and sits below its vowel's F1 (above it the folds are locked or jumped:
runs/s1). `command(f0, P, F1)` inverts it per frame: the Q whose F0 is the target, by interpolation in (P, F1) then log Q.
"""
import os, sys, json, numpy as np
import cfg  # noqa: F401
from concurrent.futures import ProcessPoolExecutor
SHAPES = ('ii', 'uu', 'ow1', 'eh', 'aa')
PS = (4.5, 5.7, 7.5, 10.0, 12.5, 15.0)          # b2: the range the breath rule gives (revision 3)
QS = (0.6, 0.8, 1.0, 1.3, 1.6, 2.0, 2.5, 3.0, 3.5, 4.2, 5.0)
HERE = os.path.dirname(os.path.abspath(__file__))
def path(body):
    t_ = os.environ.get('PM_TAG', '')
    p_ = _path(body)
    return p_[:-5] + '_' + t_ + '.json' if t_ else p_


def _path(body):
    """d35: the map of THIS voice. V2_VOICE = s (continuous body) has its own maps, pitch_map_s<s>.json, built per
    voices.json type; another s takes the nearest built map (its F0_Q1 rescales it, see command). Unset: by body."""
    if os.environ.get('V2_VOICE', '') != '':
        s = float(os.environ['V2_VOICE']); d = os.path.join(HERE, '..', 'renders')
        own = os.path.join(d, 'pitch_map_s%+.2f.json' % s)
        if os.path.exists(own) or os.environ.get('PM_BUILD'): return own
        import glob, re
        have = [(abs(float(re.search(r'_s([+-][0-9.]+)\.json', f).group(1)) - s), f) for f in glob.glob(os.path.join(d, 'pitch_map_s*.json'))]
        if have: return min(have)[1]
    return os.path.join(HERE, '..', 'renders', 'pitch_map_%s.json' % body)

def _row(arg):
    v, P0 = arg
    import f1_lock as FL, score as SC, sv_fit
    x = SC.targets()[v]; A, L = SC.frame_areas(x, 47); F1 = float(sv_fit.formants4(A, L)[0])
    rows = [(q,) + tuple(FL.held(x, q, P0)) for q in QS]
    top = max(r[3] for r in rows)
    ok = [bool(r[1] > 0 and r[2] >= 0.5 and r[3] >= top - 10 and r[1] < 0.99 * F1) for r in rows]
    # keep the monotone run from the bottom (a lock / jump ends the usable part)
    good, last = [], 0.0
    for r, o in zip(rows, ok):
        if not o or r[1] <= last: break
        good.append((r[0], r[1])); last = r[1]
    return dict(vowel=v, P0=P0, F1=F1, rows=[list(map(float, r)) for r in rows], good=good)

def body_hash():
    """d35: the body the map was measured on (body.json values, sorted): a map from another body is stale"""
    import hashlib
    B = json.load(open(os.path.join(HERE, 'body.json')))
    return hashlib.sha1(json.dumps({k: (B[k]['value'] if isinstance(B[k], dict) else B[k]) for k in sorted(B)}, sort_keys=True).encode()).hexdigest()[:12]


def build():
    import v2
    with ProcessPoolExecutor(2) as ex:
        R = list(ex.map(_row, [(v, p) for v in SHAPES for p in PS]))
    json.dump(dict(body=v2.BODY, F0_Q1=v2.F0_Q1, body_hash=body_hash(), rows=R), open(path(v2.BODY), 'w'), indent=1)
    for r in R:
        print('%-3s P %4.1f F1 %4.0f  usable to Q %.1f / %4.0f Hz' % (r['vowel'], r['P0'], r['F1'], r['good'][-1][0] if r['good'] else 0, r['good'][-1][1] if r['good'] else 0))

_M = {}
def _load():
    import v2
    if not _M:
        D = json.load(open(path(v2.BODY))); _M['F0_Q1'] = D['F0_Q1']
        if D.get('body_hash') != body_hash():
            # d35: the map was measured on another body (body.json changed since): its commands are off by up to
            # several semitones and the ear's large corrections make the pitch hunt. Rebuild: pitch_map2.py build
            sys.stderr.write('pitch_map2: WARNING %s is stale (body.json changed since it was built)\n' % os.path.basename(path(v2.BODY)))
        _M['rows'] = [(r['P0'], r['F1'], np.log(np.array([g[0] for g in r['good']])), np.log(np.array([g[1] for g in r['good']]))) for r in D['rows'] if len(r['good']) >= 3]
    return _M

def _q_at(f0, P, F1):
    """log Q for one target: per measured row, log Q at log f0 (linear in log-log, extrapolated with the end slope), then
    weights by inverse distance in (P / 2.5 cmH2O, F1 / 100 Hz) over the four nearest rows"""
    M = _load(); lf = np.log(f0); est, w = [], []
    for P0, F, lq, lf0 in M['rows']:
        if lf <= lf0[-1]:
            e = np.interp(lf, lf0, lq) if lf >= lf0[0] else lq[0] + (lf - lf0[0]) * (lq[1] - lq[0]) / (lf0[1] - lf0[0])
        else:            # above the row's usable top: its last slope (the plan's vowel opening keeps the note below F1)
            e = lq[-1] + (lf - lf0[-1]) * (lq[-1] - lq[-2]) / max(lf0[-1] - lf0[-2], 1e-3)
        d = np.hypot((P - P0) / 2.5, (F1 - F) / 100.0)
        est.append(e); w.append(d)
    o = np.argsort(w)[:4]; ww = 1.0 / (np.array(w)[o] + 0.05)
    return float(np.sum(ww * np.array(est)[o]) / np.sum(ww))

def top():
    """plan revision 7 (c): the highest command the map measured (its top tension Q x F0_Q1, Hz); inf without a map.
    Above it the inversion extrapolated to Q 225 (runs/s7, fault 3), where the folds' own explicit step fails."""
    import v2
    if 'top' not in _M:
        p = path(v2.BODY)
        if not os.path.exists(p): return float('inf')
        D = json.load(open(p)); _M['top'] = max(r[0] for R in D['rows'] for r in R['rows']) * D['F0_Q1']
    return _M['top']

def command(f0, P, F1):
    """per frame: target f0 (Hz), lung pressure (cmH2O), F1 (Hz) -> the f0 command v2 needs (Q x F0_Q1), never above
    the map's measured top (revision 7 (c); SPEAKER_CMDTOP=0: unbounded, as before)"""
    M = _load(); f0 = np.asarray(f0, float); out = np.zeros_like(f0)
    for i, (a, b, c) in enumerate(zip(f0, np.broadcast_to(P, f0.shape), np.broadcast_to(F1, f0.shape))):
        out[i] = np.exp(_q_at(a, b, c)) * M['F0_Q1'] if a > 0 else 0.0     # Q x the map's F0_Q1: v2 divides by its own
    if os.environ.get('SPEAKER_CMDTOP', '1') == '1':
        out = np.minimum(out, top())
    return out

if __name__ == '__main__':
    if sys.argv[1] == 'build': build()
