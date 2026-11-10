"""Yardsticks (plan-2026-11-11 step 1a; research/runs/y1/note.md): event measures for what the ear named.

    python3 yardsticks.py tol                    the men's tolerances (man2 vs man1 on the 64 bench phrases) -> y1/tol.json
    python3 yardsticks.py check                  hit rate on research/listening/events.json + the 6 asp9 pairs -> y1/check.json
    python3 yardsticks.py run <tag> [fast|full]  per family: share of tokens beyond the men's tolerance -> runs/<tag>/yard.json

Every measure is ours - the same man at the same timing, per token (a phone of his labels), in dB, octaves or cents.
Families (what the ear named, session 1-2 notes): cut (clicks, cuts, quick switches), stop (closing hiss, dead hold,
missing release, d heard as t), glide (w r l y m n ng: depth, hiss, colour), fric (level, peak, colour, voicing),
pitch (per vowel), balance (vowel spectrum re 100-500 Hz, per phrase).
Scale per feature and phone: the median of |man2 - man1| over his tokens of that phone (other man of the same song,
aligned by label as human_bench.compare does), pooled over the family when a phone has fewer than MIN_N pairs. A token's
score is its worst feature in those scales; it is flagged above the p75 of the men's own scores in the family, so the
other man is flagged on 25 % of his tokens by construction (per-feature p75s with "any feature" flagged him on > 50 %).
Nothing here is fitted to the events: the windows are the ones stop_edges.py and the brief already used, or the
phone's own interval.
"""
import os, sys, json, glob
import numpy as np
import human_bench as HB
from scipy.signal import stft

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'research', 'runs', 'y1')
MIN_N = 8          # tokens of a phone below which its tolerance is the family's (hand-picked: a p75 of fewer is noise)
Q = 75             # the men's percentile a token must exceed to be flagged (plan: "beyond the men")
FLOOR = -60.0

FAM = {**{p: 'stop' for p in ('b', 'd', 'g', 'p', 't', 'k')},
       **{p: 'fric' for p in ('f', 'th', 's', 'sh', 'v', 'dh', 'z', 'zh', 'hh', 'ch', 'jh')},
       **{p: 'glide' for p in ('w', 'r', 'l', 'y', 'm', 'n', 'ng')}}
FEATS = dict(stop=('closing', 'hold', 'release', 'hold_voice', 'burst_oct'),
             fric=('level', 'peak_oct', 'cent_oct', 'voice'),
             glide=('depth', 'hiss', 'cent_lo', 'cent_mid'),
             cut=('jump', 'dip', 'crest'),
             pitch=('cents', 'wobble'))
BANDS = ((500, 1000), (1000, 2000), (2000, 3000), (3000, 5000), (5000, 8000), (8000, 12000))


# ------------------------------------------------------------------ signal
class Sig:
    """one file: a short-time power spectrum (8 ms window, 2 ms hop) and its vowel reference level"""
    def __init__(self, x, sr, seg):
        self.x, self.sr, self.seg = x, sr, seg
        nper = int(0.008 * sr); hop = int(0.002 * sr)
        f, t, Z = stft(x, sr, nperseg=nper, noverlap=nper - hop, boundary=None, padded=False)
        self.f, self.t, self.P = f, t + 0.004, np.abs(Z) ** 2 + 1e-20
        lf = self.band(100, 5000)
        self.ref = np.median([np.mean(lf[(self.t >= a) & (self.t < b)]) for a, b, p in seg if p in HB.VOWELS and b - a > 0.02])

    def band(self, lo, hi):
        k = (self.f >= lo) & (self.f < hi)
        return self.P[k].sum(0)

    def db(self, s, a, b, how=np.mean):
        m = (self.t >= a) & (self.t < b)
        if not m.any():
            m = np.zeros_like(m); m[np.argmin(np.abs(self.t - 0.5 * (a + b)))] = True
        return max(FLOOR, 10 * np.log10(how(s[m]) / self.ref + 1e-20))

    def cent(self, a, b, lo, hi):
        """power-weighted mean log2 frequency in [lo, hi), frames in [a, b)"""
        m = (self.t >= a) & (self.t < b); k = (self.f >= lo) & (self.f < hi)
        if not m.any(): m[np.argmin(np.abs(self.t - 0.5 * (a + b)))] = True
        S = self.P[k][:, m].mean(1)
        return float(np.sum(S * np.log2(self.f[k])) / np.sum(S))

    def peak(self, a, b, lo, hi):
        m = (self.t >= a) & (self.t < b); k = (self.f >= lo) & (self.f < hi)
        if not m.any(): m[np.argmin(np.abs(self.t - 0.5 * (a + b)))] = True
        S = np.convolve(self.P[k][:, m].mean(1), np.ones(5) / 5, 'same')     # 5 bins = 625 Hz smoothing
        return float(np.log2(self.f[k][np.argmax(S)]))


def vowel_level(S, seg, i, side):
    """level of the nearest vowel before (side -1) / after (+1) phone i, middle half, 0.1-5 kHz; None if none adjacent"""
    j = i + side
    while 0 <= j < len(seg):
        a, b, p = seg[j]
        if p in HB.VOWELS:
            return S.db(S.band(100, 5000), a + 0.25 * (b - a), b - 0.25 * (b - a))
        if abs(j - i) > 1: return None
        j += side
    return None


# ------------------------------------------------------------------ features per token
def feats(S, seg, i, fam):
    a, b, p = seg[i]; d = b - a
    if fam == 'stop':
        hf, vf = S.band(3000, 8000), S.band(100, 1000)
        # the release: the frame of the largest 2-8 kHz level in the last 60 % of the label and 20 ms after (a burst detector
        # that treats the man and ours alike; the men's labels hold closure and release, stage 1 batch C)
        br = S.band(2000, 8000); m = (S.t >= a + 0.4 * d) & (S.t < b + 0.02)
        tr = S.t[m][np.argmax(br[m])] if m.any() else b
        h0, h1 = a + 0.015, max(a + 0.02, tr - 0.01)
        return dict(closing=S.db(hf, a, a + 0.015), hold=S.db(hf, h0, h1, np.median), release=S.db(hf, tr - 0.005, tr + 0.01),
                    hold_voice=S.db(vf, h0, h1, np.median), burst_oct=S.cent(tr - 0.005, tr + 0.01, 1000, 10000))
    if fam == 'fric':
        m0, m1 = a + 0.25 * d, b - 0.25 * d
        if p in ('ch', 'jh'): m0 = a + 0.5 * d                       # the fricative half of the affricate
        return dict(level=S.db(S.band(1000, 10000), m0, m1), peak_oct=S.peak(m0, m1, 1000, 10000),
                    cent_oct=S.cent(m0, m1, 1000, 10000), voice=S.db(S.band(100, 1000), m0, m1))
    if fam == 'glide':
        m0, m1 = a + 0.3 * d, b - 0.3 * d
        lv = S.db(S.band(100, 5000), m0, m1)
        nb = [v for v in (vowel_level(S, seg, i, -1), vowel_level(S, seg, i, 1)) if v is not None]
        return dict(depth=lv - (np.mean(nb) if nb else 0.0), hiss=S.db(S.band(3000, 8000), m0, m1) - lv,
                    cent_lo=S.cent(m0, m1, 300, 3000), cent_mid=S.cent(m0, m1, 1500, 3500))
    if fam == 'cut':
        # the consonant and 30 ms either side: largest broadband level step between 2 ms frames, the deepest level, and the
        # crest of the 4-10 kHz band (a click is a spike above its surroundings)
        w0, w1 = a - 0.03, b + 0.03; m = (S.t >= w0) & (S.t < w1)
        L = 10 * np.log10(S.band(100, 10000)[m] / S.ref + 1e-20); L = np.maximum(L, FLOOR)
        hb = S.band(4000, 10000)[m]
        return dict(jump=float(np.max(np.abs(np.diff(L)))) if len(L) > 1 else 0.0, dip=float(L.min()) if len(L) else FLOOR,
                    crest=float(10 * np.log10(hb.max() / (np.median(hb) + 1e-20))) if len(hb) else 0.0)
    raise ValueError(fam)


def pitch_feats(x, sr, seg):
    import parselmouth
    p = parselmouth.Sound(np.asarray(x, float), sr).to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=500)
    tt, ff = p.xs(), p.selected_array['frequency']
    out = {}
    for i, (a, b, ph) in enumerate(seg):
        if ph not in HB.VOWELS or b - a < 0.08: continue
        m = (tt >= a + 0.2 * (b - a)) & (tt < b - 0.2 * (b - a)) & (ff > 0)
        if m.sum() < 4: continue
        c = 1200 * np.log2(ff[m])
        out[i] = dict(cents=float(np.median(c)), wobble=float(np.std(c - np.polyval(np.polyfit(tt[m], c, 1), tt[m]))))
    return out


def balance(S, seg):
    """vowel spectrum re its 100-500 Hz, per band (the brief's "muffled" numbers)"""
    m = np.zeros_like(S.t, bool)
    for a, b, p in seg:
        if p in HB.VOWELS: m |= (S.t >= a + 0.25 * (b - a)) & (S.t < b - 0.25 * (b - a))
    spec = S.P[:, m].mean(1); f = S.f
    r = spec[(f >= 100) & (f < 500)].sum()
    return [float(10 * np.log10(spec[(f >= lo) & (f < hi)].sum() / r)) for lo, hi in BANDS]


def tokens(S):
    """all features of one file: {(family, index): {feature: value}} + pitch + balance"""
    out = {}; seg = S.seg
    for i, (a, b, p) in enumerate(seg):
        if b - a < 0.03: continue
        fam = FAM.get(p)
        if fam: out[(fam, i)] = feats(S, seg, i, fam)
        if p not in HB.VOWELS: out[('cut', i)] = feats(S, seg, i, 'cut')
    for i, v in pitch_feats(S.x, S.sr, seg).items(): out[('pitch', i)] = v
    return out, balance(S, seg)


# ------------------------------------------------------------------ files
def load(fn):
    J = json.load(open(os.path.join(HB.REN, fn + '.json'))); HB.ensure_files(fn, J)
    seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
    return J, seg


_CACHE = {}
def sig(path, seg):
    if path not in _CACHE:
        sr, x = HB.read_wav(path); _CACHE[path] = tokens(Sig(x, sr, seg))
    return _CACHE[path]


def man_of(J, seg):
    return sig(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (J['name'], J['idx'])), seg)


def other_man(J):
    """the other man's version of the phrase, cut as human_bench.compare cuts it, and the label alignment"""
    name2 = HB.other_man(J['name'])
    n, k2, a2, b2, seg2 = HB.match_phrase(J['seg'], name2)
    sr, x2 = HB.read_wav(os.path.join(HB.NUS_WAV, name2 + '.wav'))
    s2 = [(a - a2 + HB.LEAD, b - a2 + HB.LEAD, p) for a, b, p in seg2]
    c = int(max(0.0, a2 - HB.LEAD) * sr)
    x2c = np.concatenate([np.zeros(int(max(0.0, HB.LEAD - a2) * sr)), x2[c:int((b2 + 0.25) * sr)]])
    s1 = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
    return tokens(Sig(x2c, sr, s2)), HB.align(s1, s2)


# ------------------------------------------------------------------ tolerances from the men
def tol():
    import bench
    D = {}                  # (family, phone, feature) -> [|m2 - m1|]
    B = []                  # per phrase: |m2 - m1| per band
    PH = {}                 # per phrase and family: the m2 token diffs (to set the phrase-level reference afterwards)
    for f, i in bench.FULL:
        fn = 'hb_%s_p%02d_r41' % (f, i)
        J, seg = load(fn)
        (T1, b1) = man_of(J, seg); (T2, b2), pairs = other_man(J)
        mp = dict(pairs)
        c1 = {k: v['cents'] for k, v in T1.items() if k[0] == 'pitch'}
        off = [c1[('pitch', a)] - T2[('pitch', b)]['cents'] for a, b in pairs if ('pitch', a) in c1 and ('pitch', b) in T2]
        key_off = float(np.median(off)) if off else 0.0          # the other man may sing in another key: compare intonation
        rows = []
        for (fam, a), v1 in T1.items():
            if a not in mp or (fam, mp[a]) not in T2: continue
            v2 = T2[(fam, mp[a])]; p = seg[a][2]
            dd = {}
            for k in FEATS[fam]:
                x = v2[k] - v1[k] + (key_off if k == 'cents' else 0.0)
                D.setdefault((fam, p, k), []).append(abs(x)); dd[k] = x
            rows.append((fam, p, dd))
        PH[fn] = rows
        B.append(np.abs(np.array(b2) - np.array(b1)))
        print('  %s: %d tokens' % (fn, len(rows)), flush=True)
    T = {}
    for (fam, p, k), v in D.items():
        T.setdefault(fam, {}).setdefault(k, {})[p] = v
    res = dict(q=Q, min_n=MIN_N, scale={}, n={}, balance=np.percentile(np.array(B), Q, 0).tolist())
    for fam, kk in T.items():
        for k, byp in kk.items():
            pooled = np.concatenate(list(byp.values()))
            for p, v in byp.items():
                res['scale'].setdefault(fam, {}).setdefault(p, {})[k] = float(np.median(v if len(v) >= MIN_N else pooled))
                res['n'].setdefault(fam, {})[p] = len(v)
            res['scale'][fam].setdefault('_pooled', {})[k] = float(np.median(pooled))
    res['thr'] = {}; share = {}
    for fam in FEATS:
        sc = [score(res, fam, p, dd) for rows in PH.values() for f_, p, dd in rows if f_ == fam]
        if sc: res['thr'][fam] = float(np.percentile(sc, Q))
    for fn, rows in PH.items():          # phrase-level reference: per phrase, the share of the other man's tokens flagged
        for fam in FEATS:
            R = [r for r in rows if r[0] == fam]
            if R: share.setdefault(fam, []).append(np.mean([flagged(res, fam, p, dd) for _, p, dd in R]))
    res['phrase_share'] = {fam: float(np.percentile(v, Q)) for fam, v in share.items()}
    res['phrase_share_median'] = {fam: float(np.median(v)) for fam, v in share.items()}
    os.makedirs(OUT, exist_ok=True); json.dump(res, open(os.path.join(OUT, 'tol.json'), 'w'), indent=1)
    return res


def scale_of(TL, fam, p, k):
    t = TL['scale'][fam]
    return max((t.get(p) or t['_pooled'])[k], 1e-6)


def score(TL, fam, p, dd):
    """the token's worst feature, in the men's median spreads"""
    return max(abs(dd[k]) / scale_of(TL, fam, p, k) for k in dd)


def flagged(TL, fam, p, dd):
    return score(TL, fam, p, dd) > TL['thr'][fam]


def excess(TL, fam, p, dd):
    """for the pairs test (y1 note: "summed |ours - man| over its tokens"): the token's |ours - man| summed over its
    features, each in the men's median spread; summed over a phrase's tokens. (The worst feature alone hid what aspiration
    changes behind a feature it does not touch.)"""
    return sum(abs(dd[k]) / scale_of(TL, fam, p, k) for k in dd)


# ------------------------------------------------------------------ ours vs the man
def diffs(fn):
    J, seg = load(fn)
    To, bo = sig(os.path.join(HB.REN, fn + '.wav'), seg); Tm, bm = man_of(J, seg)
    D = {k: {f: To[k][f] - Tm[k][f] for f in To[k]} for k in To if k in Tm}
    return seg, D, (np.array(bo) - np.array(bm)).tolist()


def phrase_flag(TL, fam, seg, D, bal):
    if fam == 'balance':
        return any(abs(x) > t for x, t in zip(bal, TL['balance'])), bal
    R = [(seg[i][2], dd) for (f, i), dd in D.items() if f == fam]
    share = float(np.mean([flagged(TL, fam, p, dd) for p, dd in R])) if R else 0.0
    return share > TL['phrase_share'][fam], share


def check():
    TL = json.load(open(os.path.join(OUT, 'tol.json')))
    E = json.load(open(os.path.join(HB.HERE, '..', 'research', 'listening', 'events.json')))
    res = dict(events=[], by_family={}, control={}, pairs={})
    named = {}          # (fn, family) -> set of named phone indices (to leave them out of the control)
    for e in E['events']:
        for tag in e['tags']:
            fn = '%s_%s' % (e['phrase'], tag)
            seg, D, bal = diffs(fn)
            fam = 'cut' if e['family'] == 'cut' else e['family']
            if e['idx']:
                hits = []
                for i in e['idx']:
                    k = (fam, i)
                    if fam == 'glide' and FAM.get(seg[i][2]) != 'glide': k = (FAM.get(seg[i][2]), i)
                    if fam == 'stop' and FAM.get(seg[i][2]) == 'fric': k = ('fric', i)
                    if k in D:
                        hits.append(dict(i=i, ph=seg[i][2], hit=bool(flagged(TL, k[0], seg[i][2], D[k])),
                                         d={f: round(v, 1) for f, v in D[k].items()}))
                        named.setdefault((fn, k[0]), set()).add(i)
                hit = bool(any(h['hit'] for h in hits))
                res['events'].append(dict(item=e['session'] + ' ' + e['item'], fn=fn, family=fam, what=e['what'], hit=hit, tokens=hits))
            else:
                hit, v = phrase_flag(TL, fam, seg, D, bal)
                named.setdefault((fn, fam), set()).add('phrase')
                res['events'].append(dict(item=e['session'] + ' ' + e['item'], fn=fn, family=fam, what=e['what'], hit=bool(hit),
                                          phrase=v if isinstance(v, list) else float(v)))
    # control: in the same heard renders, the tokens of the family's phones (and phrases) nobody named
    heard = sorted({ev['fn'] for ev in res['events']})
    for fam in ('stop', 'fric', 'glide', 'cut', 'pitch', 'balance'):
        tok, phr = [], []
        for fn in heard:
            seg, D, bal = diffs(fn); nm = named.get((fn, fam), set())
            if fam != 'balance':
                tok += [flagged(TL, fam, seg[i][2], dd) for (f, i), dd in D.items() if f == fam and i not in nm]
            if 'phrase' not in nm and fam in ('cut', 'pitch', 'balance'):
                phr.append(bool(phrase_flag(TL, fam, seg, D, bal)[0]))
        ev = [x for x in res['events'] if x['family'] == fam]
        res['by_family'][fam] = dict(n=len(ev), hit=float(np.mean([x['hit'] for x in ev])) if ev else None,
                                     token_events=sum(1 for x in ev if 'tokens' in x),
                                     token_hit=float(np.mean([x['hit'] for x in ev if 'tokens' in x])) if any('tokens' in x for x in ev) else None,
                                     phrase_hit=float(np.mean([x['hit'] for x in ev if 'phrase' in x])) if any('phrase' in x for x in ev) else None)
        res['control'][fam] = dict(tokens=len(tok), token_flag_rate=float(np.mean(tok)) if tok else None,
                                   phrases=len(phr), phrase_flag_rate=float(np.mean(phr)) if phr else None)
    # pairs: asp9 vs 1x, per family, summed excess over the family's tokens (balance: summed band excess)
    for pr in E['asp9_pairs']:
        row = dict(ear=pr['ear'])
        for fam in ('stop', 'fric', 'glide', 'cut', 'pitch', 'balance'):
            sc = {}
            for tag in ('s1_c2_asp9', 's1_c1f'):
                seg, D, bal = diffs('%s_%s' % (pr['phrase'], tag))
                if fam == 'balance':
                    sc[tag] = sum(abs(x) / t for x, t in zip(bal, TL['balance']))
                else:
                    sc[tag] = sum(excess(TL, fam, seg[i][2], dd) for (f, i), dd in D.items() if f == fam)
            a, b = sc['s1_c2_asp9'], sc['s1_c1f']
            row[fam] = dict(asp9=round(a, 2), x1=round(b, 2),
                            prefers='same' if abs(a - b) <= 0.02 * max(a, b, 1e-9) else ('asp9' if a < b else 'x1'))
        res['pairs'][pr['phrase']] = row
    res['pairs_summary'] = {fam: sum(1 for r in res['pairs'].values() if r[fam]['prefers'] == 'asp9')
                            for fam in ('stop', 'fric', 'glide', 'cut', 'pitch', 'balance')}
    json.dump(res, open(os.path.join(OUT, 'check.json'), 'w'), indent=1)
    return res


def print_check(res):
    print('%-8s %3s %6s %6s %6s | %s' % ('family', 'n', 'hit', 'tok', 'phr', 'control: tokens flagged / phrases flagged   | pairs asp9 of 6'))
    for fam, v in res['by_family'].items():
        c = res['control'][fam]; f = lambda x: '   -  ' if x is None else '%5.0f%%' % (100 * x)
        print('%-8s %3d %s %s %s | %s of %4d   %s of %3d        | %d' % (fam, v['n'], f(v['hit']), f(v['token_hit']), f(v['phrase_hit']),
              f(c['token_flag_rate']), c['tokens'], f(c['phrase_flag_rate']), c['phrases'], res['pairs_summary'][fam]))


def run(tag, which='fast'):
    import bench
    TL = json.load(open(os.path.join(OUT, 'tol.json')))
    ph = dict(fast=bench.FAST, full=bench.FULL)[which]
    out = {}
    for fam in ('stop', 'fric', 'glide', 'cut', 'pitch', 'balance'):
        tok, phr = [], []
        for f, i in ph:
            seg, D, bal = diffs(bench.fn_of(f, i, tag))
            if fam != 'balance': tok += [flagged(TL, fam, seg[k][2], dd) for (ff, k), dd in D.items() if ff == fam]
            phr.append(bool(phrase_flag(TL, fam, seg, D, bal)[0]))
        out[fam] = dict(token_flag=float(np.mean(tok)) if tok else None, phrase_flag=float(np.mean(phr)))
    d = os.path.join(HB.HERE, '..', 'research', 'runs', tag); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, 'yard.json'), 'w'), indent=1)
    return out


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'tol':
        r = tol(); print(json.dumps(r['phrase_share'])); print('balance', [round(x, 1) for x in r['balance']])
    elif cmd == 'check':
        print_check(check())
    elif cmd == 'run':
        print(json.dumps(run(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'fast'), indent=1))
