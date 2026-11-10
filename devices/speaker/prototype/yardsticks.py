"""Yardsticks (plan-2026-11-11 step 1a, revision 1): a gap table per class and feature, ours - the same man at the same timing.

    python3 yardsticks.py tol                     the men's spread (other man of the song, 64 bench phrases) -> runs/y1/tol.json
    python3 yardsticks.py run <tag> [fast|full]   the gap table -> runs/<tag>/yard.json (and printed)
    python3 yardsticks.py agree                   every answered listening pair vs every feature -> listening/agreement.json
    python3 yardsticks_valid.py                   known damage on the men's own files: which features see it -> runs/y1/valid.json

Per token (a phone of the man's labels) and feature: ours - man, in dB, octaves or cents. Families (what the ear named,
sessions 1-2): stop (closing hiss, hold, hold voicing = d vs t, burst rise over the hold, burst colour, breath after the
release, 10-40 ms after the burst), fric (level, peak, colour, voicing), glide (w r l y m n ng: depth re the vowels, hiss, colour), cut (largest
2 ms level step, deepest level, 4-10 kHz crest; every consonant +-30 ms), pitch (per vowel against the man's own track:
median offset and the p90 deviation inside the vowel), balance (vowel spectrum re 100-500 Hz, per phrase, six bands).
A feature is "beyond the men" on a token when |ours - man| exceeds the p75 of |man2 - man1| for that phone (other man of
the same song, aligned by label as human_bench.compare does; pooled over the family below MIN_N tokens). Pitch: 50 cents
(the plan's number for an audible wrong note; two men phrase a note differently, so their spread is not the yardstick).
y1's first version (worst-feature score, events check) is in git at f34ccd1; its record is runs/y1/check.json.
The measures size gaps; the ear decides what is kept (plan revision 1).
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
FEATS = dict(stop=('closing', 'hold_voice', 'breath'),
             fric=('level', 'cent_oct', 'voice'),
             glide=('depth', 'hiss'),
             cut=('jump', 'dip', 'crest'),
             pitch=('cents', 'dev90'))
# Kept: features that pass the known-damage test (yardsticks_valid.py, 64 men's phrases; runs/y1/valid.json).
# Dropped 2026-11-11 (still computed, not in the table): burst level and burst rise over the hold (a removed burst seen
# on 58-59 % after three detector fixes: the next vowel's onset is then read as the burst; needs a detector that knows
# where the vowel starts); the hold's 3-8 kHz level (hiss in the hold seen on 77 %: two men's holds differ by 12.6 dB at
# p75; dead holds are covered by cut.dip); burst colour, fricative peak, glide colours (no damage test for them yet).
PITCH_THR = 50.0   # cents (plan step 2 P3 / y1 revision 1)
NOT_VALID = ('0.5-1', '2-3')     # balance bands whose damage test failed (79.7 %, 38 %): their level is reported, not their flags
BANDS = ((500, 1000), (1000, 2000), (2000, 3000), (3000, 5000), (5000, 8000), (8000, 12000))


# ------------------------------------------------------------------ signal
class Sig:
    """one file: a short-time power spectrum (8 ms window, 2 ms hop) and its vowel reference level"""
    def __init__(self, x, sr, seg):
        self.x, self.sr, self.seg = x, sr, seg
        nper = int(0.008 * sr); hop = int(0.002 * sr)
        f, t, Z = stft(x, sr, nperseg=nper, noverlap=nper - hop, boundary=None, padded=False)
        self.f, self.t, self.P = f, t, np.abs(Z) ** 2 + 1e-20      # t = window centres (boundary=None)
        lf = self.band(100, 5000)
        self.ref = np.median([np.mean(lf[(self.t >= a) & (self.t < b)]) for a, b, p in seg if p in HB.VOWELS and b - a > 0.02])

    def hp(self):
        if not hasattr(self, '_hp'):
            from scipy.signal import butter, sosfiltfilt
            self._hp = sosfiltfilt(butter(4, [4000, 10000], 'band', fs=self.sr, output='sos'), self.x)
        return self._hp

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



def release_time(S, a, b):
    """the burst: the first 2 ms frame (2-8 kHz, inside the label) whose level is 15 dB above the lowest level before it —
    stage 1 batch C's rule (a 15 dB rise after the closure minimum), scanned forward so that what follows the burst cannot
    move it; if nothing rises 15 dB, the largest level after the minimum. The same detector for the man and for ours."""
    br = S.band(2000, 8000); m = (S.t >= a) & (S.t < b + 0.005)
    if m.sum() < 3: return b
    t = S.t[m]; L = 10 * np.log10(np.convolve(br[m], np.ones(3) / 3, 'same') + 1e-30)
    up = np.nonzero(L >= np.minimum.accumulate(L) + 15)[0]
    if len(up): return float(t[up[0]])
    k0 = int(np.argmin(L)); return float(t[k0 + int(np.argmax(L[k0:]))])


# ------------------------------------------------------------------ features per token
def feats(S, seg, i, fam):
    a, b, p = seg[i]; d = b - a
    if fam == 'stop':
        hf, vf = S.band(3000, 8000), S.band(100, 1000)
        tr = release_time(S, a, b)
        h0, h1 = a + 0.015, max(a + 0.02, tr - 0.01)
        hold = S.db(hf, h0, h1, np.median)
        b0, b1 = tr + 0.01, tr + 0.04                          # breath / aspiration: 10-40 ms after the burst (labels end
        #   a median 5 ms after it, so the label's end cannot bound the window; English VOT of p t k is 40-80 ms)
        # closing: frames whose 8 ms window lies inside the first 15 ms of the stop
        return dict(closing=S.db(hf, a + 0.004, a + 0.011), hold=hold, hold_voice=S.db(vf, h0, h1, np.median),
                    burst=S.db(hf, tr - 0.005, tr + 0.01), rise=S.db(hf, tr - 0.005, tr + 0.01) - hold, burst_oct=S.cent(tr - 0.005, tr + 0.01, 1000, 10000),
                    breath=S.db(hf, b0, b1))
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
        w0, w1 = a - 0.03, b + 0.03; m = (S.t >= w0) & (S.t < w1)
        L = 10 * np.log10(S.band(100, 10000)[m] / S.ref + 1e-20); L = np.maximum(L, FLOOR)
        # crest of the 4-10 kHz band at 1 ms resolution (an 8 ms frame smears a 1 ms click: 79.6 % seen at 8 ms)
        k0, k1 = max(0, int(w0 * S.sr)), min(len(S.x), int(w1 * S.sr)); h = S.hp()[k0:k1]; nf = len(h) // int(0.001 * S.sr)
        e = (h[:nf * int(0.001 * S.sr)] ** 2).reshape(nf, -1).mean(1) if nf > 2 else np.ones(3)
        return dict(jump=float(np.max(np.abs(np.diff(L)))) if len(L) > 1 else 0.0, dip=float(L.min()) if len(L) else FLOOR,
                    crest=float(10 * np.log10(e.max() / (np.median(e) + 1e-20))))
    raise ValueError(fam)


def pitch_track(x, sr):
    import parselmouth
    p = parselmouth.Sound(np.asarray(x, float), sr).to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=500)
    return p.xs(), p.selected_array['frequency']


def balance(S, seg):
    """vowel spectrum re its 100-500 Hz, per band (the brief's "muffled" numbers)"""
    m = np.zeros_like(S.t, bool)
    for a, b, p in seg:
        if p in HB.VOWELS: m |= (S.t >= a + 0.25 * (b - a)) & (S.t < b - 0.25 * (b - a))
    spec = S.P[:, m].mean(1); f = S.f
    r = spec[(f >= 100) & (f < 500)].sum()
    return [float(10 * np.log10(spec[(f >= lo) & (f < hi)].sum() / r)) for lo, hi in BANDS]


def tokens(S):
    """all features of one file: {(family, index): {feature: value}}, the pitch track, the balance"""
    out = {}; seg = S.seg
    for i, (a, b, p) in enumerate(seg):
        if b - a < 0.03: continue
        fam = FAM.get(p)
        if fam: out[(fam, i)] = feats(S, seg, i, fam)
        if p not in HB.VOWELS: out[('cut', i)] = feats(S, seg, i, 'cut')
    return out, pitch_track(S.x, S.sr), balance(S, seg)


def pitch_diff(seg, po, pm):
    """per vowel (>= 80 ms, middle 60 %, both voiced on >= 4 frames): median ours - man in cents, and the p90 of the
    deviation from that median (an odd glide or wobble inside the note)"""
    (to, fo), (tm, fm) = po, pm
    out = {}
    for i, (a, b, p) in enumerate(seg):
        if p not in HB.VOWELS or b - a < 0.08: continue
        q = np.arange(a + 0.2 * (b - a), b - 0.2 * (b - a), 0.005)
        o = np.interp(q, to, fo, left=0, right=0); m = np.interp(q, tm, fm, left=0, right=0)
        # interp across an unvoiced (0) frame gives a false value: keep frames where both neighbours are voiced
        vo = np.interp(q, to, (fo > 0).astype(float)) > 0.999; vm = np.interp(q, tm, (fm > 0).astype(float)) > 0.999
        k = vo & vm
        if k.sum() < 4: continue
        c = 1200 * np.log2(o[k] / m[k]); med = float(np.median(c))
        out[('pitch', i)] = dict(cents=med, dev90=float(np.percentile(np.abs(c - med), 90)))
    return out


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


# ------------------------------------------------------------------ the men's spread
def tol():
    import bench
    D = {}; B = []
    for f, i in bench.FULL:
        fn = 'hb_%s_p%02d_r41' % (f, i)
        J, seg = load(fn)
        T1, _, b1 = man_of(J, seg); (T2, _, b2), pairs = other_man(J)
        mp = dict(pairs); n = 0
        for (fam, a), v1 in T1.items():
            if a not in mp or (fam, mp[a]) not in T2: continue
            v2 = T2[(fam, mp[a])]; p = seg[a][2]; n += 1
            for k in FEATS[fam]:
                D.setdefault((fam, p, k), []).append(abs(v2[k] - v1[k]))
        B.append(np.abs(np.array(b2) - np.array(b1)))
        print('  %s: %d tokens' % (fn, n), flush=True)
    res = dict(q=Q, min_n=MIN_N, thr={}, n={}, balance=np.percentile(np.array(B), Q, 0).tolist(), bands=BANDS)
    T = {}
    for (fam, p, k), v in D.items(): T.setdefault(fam, {}).setdefault(k, {})[p] = v
    for fam, kk in T.items():
        for k, byp in kk.items():
            pooled = np.concatenate(list(byp.values()))
            for p, v in byp.items():
                res['thr'].setdefault(fam, {}).setdefault(p, {})[k] = float(np.percentile(v if len(v) >= MIN_N else pooled, Q))
                res['n'].setdefault(fam, {})[p] = len(v)
            res['thr'][fam].setdefault('_pooled', {})[k] = float(np.percentile(pooled, Q))
    os.makedirs(OUT, exist_ok=True); json.dump(res, open(os.path.join(OUT, 'tol.json'), 'w'), indent=1)
    return res


def thr(TL, fam, p, k):
    if fam == 'pitch': return PITCH_THR
    t = TL['thr'][fam]
    return (t.get(p) or t['_pooled'])[k]


def beyond(TL, fam, p, k, x):
    return abs(x) > thr(TL, fam, p, k)


# ------------------------------------------------------------------ ours vs the man
def compare(T_o, T_m, seg):
    """feature differences ours - man: {(family, i): {feature: diff}} (pitch included), balance diff per band"""
    (To, po, bo), (Tm, pm, bm) = T_o, T_m
    D = {k: {f: To[k][f] - Tm[k][f] for f in FEATS[k[0]]} for k in To if k in Tm}
    D.update(pitch_diff(seg, po, pm))
    return D, (np.array(bo) - np.array(bm)).tolist()


def diffs(fn):
    J, seg = load(fn)
    return (seg,) + compare(sig(os.path.join(HB.REN, fn + '.wav'), seg), man_of(J, seg), seg)


def run(tag, which='fast', quiet=False):
    """the gap table: per family and feature, n, median signed ours - man, median |ours - man|, the men's p75 (median over
    the phones present), share of tokens beyond the men; balance per band"""
    import bench
    TL = json.load(open(os.path.join(OUT, 'tol.json')))
    ph = dict(fast=bench.FAST, full=bench.FULL)[which]
    acc, bal = {}, []
    for f, i in ph:
        seg, D, b = diffs(bench.fn_of(f, i, tag)); bal.append(b)
        for (fam, k), dd in D.items():
            for ft, x in dd.items():
                acc.setdefault((fam, ft), []).append((x, thr(TL, fam, seg[k][2], ft), seg[k][2]))
    out = dict(tag=tag, which=which, phrases=len(ph), table={}, balance={})
    for fam in ('stop', 'fric', 'glide', 'cut', 'pitch'):
        for ft in FEATS[fam]:
            v = acc.get((fam, ft), [])
            if not v: continue
            x = np.array([a for a, _, _ in v]); t = np.array([b for _, b, _ in v])
            out['table'].setdefault(fam, {})[ft] = dict(n=len(v), median=float(np.median(x)), abs=float(np.median(np.abs(x))),
                                                       men=float(np.median(t)), beyond=float(np.mean(np.abs(x) > t)))
    for (fam, ft), v in acc.items():                    # per phone (n >= 5): the numbers steps 4-6 set their criteria in
        if ft not in FEATS.get(fam, ()): continue
        for p in sorted({q for _, _, q in v}):
            w = [(a, b) for a, b, q in v if q == p]
            if len(w) < 5: continue
            x = np.array([a for a, _ in w]); t = np.array([b for _, b in w])
            out.setdefault('by_phone', {}).setdefault(fam, {}).setdefault(p, {})[ft] = dict(
                n=len(w), median=float(np.median(x)), beyond=float(np.mean(np.abs(x) > t)))
    B = np.array(bal)
    for (lo, hi), col, t in zip(BANDS, B.T, TL['balance']):
        out['balance']['%g-%g kHz' % (lo / 1000, hi / 1000)] = dict(median=float(np.median(col)), men=t, beyond=float(np.mean(np.abs(col) > t)))
    d = os.path.join(HB.HERE, '..', 'research', 'runs', tag); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, 'yard%s.json' % ('' if which == 'full' else '_fast')), 'w'), indent=1)
    if not quiet: print_table(out)
    return out


def print_table(out):
    print('%s (%s, %d phrases): ours - man; |.| median; men p75; share beyond the men' % (out['tag'], out['which'], out['phrases']))
    for fam, ff in out['table'].items():
        for ft, v in ff.items():
            print('  %-6s %-10s n %4d  %+7.2f  |%6.2f|  men %5.2f  beyond %3.0f%%' % (fam, ft, v['n'], v['median'], v['abs'], v['men'], 100 * v['beyond']))
    for b, v in out['balance'].items():
        nv = any(b.startswith(q + ' ') for q in NOT_VALID)
        print('  balance %-11s %+6.1f dB  men %4.1f  beyond %3.0f%%%s' % (b, v['median'], v['men'], 100 * v['beyond'], '  (not validated)' if nv else ''))


# ------------------------------------------------------------------ the ear's pairs against every feature
def agree():
    """every answered pair (sessions in listening/): per feature, which version is closer to the man (sum over the phrase's
    tokens of |ours - man| in the men's p75), and whether that is the ear's pick. Logged; a feature may decide small changes
    alone after 10 of 12 fresh pairs in which it differs (plan revision 1)."""
    TL = json.load(open(os.path.join(OUT, 'tol.json')))
    L = os.path.join(HB.HERE, '..', 'research', 'listening')
    rows = []
    for sess in ('calib1', 's2'):
        key = json.load(open(os.path.join(L, sess + '.key.json')))['pairs']; ans = json.load(open(os.path.join(L, sess + '.answers.json')))['answers']
        for item, v in sorted(key.items()):
            a = ans.get(item, {}).get('pick')
            if a is None: continue
            ear = v[a] if a in 'AB' else 'same'
            sc = {}
            for side in ('A', 'B'):
                seg, D, bal = diffs('%s_%s' % (v['fn'], v[side]))
                for (fam, k), dd in D.items():
                    for ft, x in dd.items():
                        sc.setdefault((fam, ft), {}).setdefault(side, 0.0)
                        sc[(fam, ft)][side] += abs(x) / max(thr(TL, fam, seg[k][2], ft), 1e-6)
                for j, (x, t) in enumerate(zip(bal, TL['balance'])):
                    sc.setdefault(('balance', '%g-%g' % (BANDS[j][0] / 1000, BANDS[j][1] / 1000)), {})[side] = abs(x) / t
            feat = {}
            for (fam, ft), s in sc.items():
                if len(s) < 2: continue
                A, B = s['A'], s['B']
                pick = 'same' if abs(A - B) <= 0.02 * max(A, B, 1e-9) else (v['A'] if A < B else v['B'])
                feat['%s.%s' % (fam, ft)] = pick
            rows.append(dict(session=sess, item=item, phrase=v['fn'], A=v['A'], B=v['B'], ear=ear, features=feat))
    summ = {}
    for r in rows:
        if r['ear'] == 'same': continue
        for f, p in r['features'].items():
            s = summ.setdefault(f, dict(differs=0, agrees=0))
            if p != 'same':
                s['differs'] += 1; s['agrees'] += p == r['ear']
    out = dict(about='Each answered listening pair against each feature (yardsticks.agree). differs = pairs with an ear pick '
               '(not same) in which the feature also picks one; agrees = of those, the same as the ear. Rule (plan revision 1): '
               'a feature may decide small changes alone after agreeing on 10 of 12 fresh pairs in which it differs.',
               pairs=rows, summary=summ)
    json.dump(out, open(os.path.join(L, 'agreement.json'), 'w'), indent=1)
    return out


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'tol':
        tol()
    elif cmd == 'run':
        run(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'fast')
    elif cmd == 'agree':
        o = agree()
        for f, s in sorted(o['summary'].items(), key=lambda kv: -kv[1]['agrees'] / max(kv[1]['differs'], 1)):
            print('  %-22s agrees %2d of %2d' % (f, s['agrees'], s['differs']))
