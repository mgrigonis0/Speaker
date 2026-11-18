"""R42 (2026-11-09): the sound atlas. Every vowel and consonant of the six NUS men (sung) as a reference; our engine (v2) on the
same sounds in isolation (a-C-a, i-C-i, u-C-u; vowels alone) and in real lines (R41); graded against the men's own spread; for a
failed consonant, a search over simple constriction shapes asks whether our tube can make it at all.

    python3 atlas.py refs | ours | search [phones...] | report
"""
import os, sys, json, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import human_bench as HB

REN = HB.REN
OUT = os.path.join(REN, 'atlas')
TAG = os.environ.get('ATLAS_TAG', '')            # '' = R42's files; 'r43' etc. for later runs
SFX = ('_' + TAG) if TAG else ''
MEN = ('JLEE', 'JTAN', 'KENN', 'SAMF', 'VKOW', 'ZHIY')
F0 = 147.0
VDUR = 0.25
CTX = ('aa', 'iy', 'uw')
os.makedirs(OUT, exist_ok=True)


def feats_of(x, sr, seg):
    """per phone of seg: R41 features (NSEG points x 40 mel bands, dB re the file's vowels)"""
    M, t = HB.melspec(x, sr); M = HB.norm_level(M, t, seg)
    return [(p, HB.phone_frames(M, t, a, b)) for a, b, p in seg]


# ------------------------------------------------------------------ references
def refs():
    R = {}
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]; man = name.split('_')[0]
        if man not in MEN: continue
        seg = [(a, b, p) for a, b, p in HB.labels(name) if p not in ('sil', 'sp') and b - a >= 0.02]
        sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
        for p, F in feats_of(x, sr, seg):
            R.setdefault(p, []).append((man, F, [b - a for a, b, q in seg if q == p][0]))
        print(name, len(seg), flush=True)
    out = {}
    for p, toks in R.items():
        F = np.stack([F for _, F, _ in toks]); men = np.array([m for m, _, _ in toks])
        d = []
        for m in MEN:                                   # leave-one-singer-out: each token vs the other men's template
            if (men == m).sum() == 0 or (men != m).sum() == 0: continue
            T = np.median(F[men != m], 0)
            d += list(np.mean(np.abs(F[men == m] - T), (1, 2)))
        durs = [b - a for a, b, q in sum(([(a, b, q) for a, b, q in HB.labels(n) if q == p]
                                          for n in [os.path.basename(g)[:-4] for g in glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))
                                                    if os.path.basename(g).split('_')[0] in MEN]), [])]
        out[p] = dict(n=len(toks), template=np.median(F, 0), p50=float(np.median(d)) if d else np.nan,
                      p90=float(np.percentile(d, 90)) if d else np.nan, dur=float(np.median(durs)))
    np.save(os.path.join(OUT, 'refs.npy'), out, allow_pickle=True)
    return out


def load_refs():
    return np.load(os.path.join(OUT, 'refs.npy'), allow_pickle=True).item()


def dist(F, ref):
    return float(np.mean(np.abs(F - ref['template'])))


# ------------------------------------------------------------------ our renders
def render_seg(seg, fn, hook=None):
    """v2 sings the phone list seg (times from 0) at F0; hook(art, areas) may change the areas; -> (wav path, seg in file clock)"""
    import score as SC, v2
    real = SC.timeline
    SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg)
    try:
        art = SC.build([], v2.CPS)
    finally:
        SC.timeline = real
    cps = v2.CPS; nf = len(art['lens'])
    areas = np.array(art['aopen'], float)
    if hook is not None:
        areas = hook(art, areas)
    N = int(nf / cps * v2.FS)
    hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    y, ug, ag = v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), np.full(nf, F0),
                         SC.breath(np.full(nf, F0), cps, N), teeth=art['teeth'], holds=hv, releases=art.get('releases'))
    path = os.path.join(OUT, fn + '.wav')
    from scipy.io import wavfile
    y = np.asarray(y, float); wavfile.write(path, 44100, (y / (np.abs(y).max() + 1e-12) * 0.9 * 32767).astype(np.int16))
    off = HB.LEAD - seg[0][0]
    return path, [(a + off, b + off, p) for a, b, p in seg]


def vcv(v, c, dur):
    return [(0.0, VDUR, v), (VDUR, VDUR + dur, c), (VDUR + dur, 2 * VDUR + dur, v)]


def score_file(path, seg, which):
    sr, x = HB.read_wav(path)
    if HB.ROOM:                                   # ours only: the recordings' measured low-frequency tail (room.py)
        import room
        x = room.tail(x, sr); x = x / (np.abs(x).max() + 1e-12)
    return [F for p, F in feats_of(x, sr, seg)][which]


def ours():
    refs_ = load_refs(); res = {}
    for p, r in sorted(refs_.items()):
        if r['n'] < 10: continue
        try:
            if p in HB.VOWELS:
                path, s = render_seg([(0.0, 0.5, p)], 'v_%s%s' % (p, SFX))
                res[p] = dict(iso=[dist(score_file(path, s, 0), r)])
            else:
                ds = []
                for v in CTX:
                    path, s = render_seg(vcv(v, p, r['dur']), '%s_%s_%s%s' % (v, p, v, SFX))
                    ds.append(dist(score_file(path, s, 1), r))
                res[p] = dict(iso=ds)
        except Exception as e:
            print('skip', p, repr(e)[:100]); continue
        print(p, np.round(res[p]['iso'], 1), 'human p90 %.1f' % r['p90'], flush=True)
    # the same phones in R41's lines (their real contexts)
    for j in sorted(glob.glob(os.path.join(REN, 'hb_*_%s.json' % (TAG or 'r41')))):
        J = json.load(open(j)); fn = os.path.basename(j)[:-5]
        s1 = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        sr, x = HB.read_wav(os.path.join(REN, fn + '.wav'))
        for (p, F) in feats_of(x, sr, s1):
            if p in res: res[p].setdefault('line', []).append(dist(F, refs_[p]))
    json.dump(res, open(os.path.join(OUT, 'ours%s.json' % SFX), 'w'))
    return res


# ------------------------------------------------------------------ can the tube make it?
def shape_hook(seg_file, k, xc, lc, ac, al, tr):
    """replace the plan's areas around phone k by a simple constriction: centre xc cm behind the lips, half-length lc cm,
    narrowest area ac cm², lip opening al cm² (None = the vowel's), raised-cosine onset / offset of tr s"""
    a, b, _ = seg_file[k]

    def hook(art, areas):
        import v2
        cps = v2.CPS; nf, nc = areas.shape
        t = np.arange(nf) / cps
        w = np.clip(np.minimum((t - (a - tr)) / tr, ((b + tr) - t) / tr), 0, 1); w = 0.5 - 0.5 * np.cos(np.pi * w)
        out = areas.copy()
        for i in np.nonzero(w > 0)[0]:
            dx = art['lens'][i] / nc
            x = (nc - 0.5 - np.arange(nc)) * dx                 # cm behind the lips, per cell
            V = areas[int(np.clip(round(a * cps) - round(tr * cps) - 1, 0, nf - 1))]   # the vowel before the consonant
            s = np.clip(1.0 - (np.abs(x - xc) - lc) / 1.0, 0, 1)                      # 1 inside, 1 cm taper
            C = np.exp(np.log(np.maximum(V, 1e-4)) + s * (np.log(ac) - np.log(np.maximum(V, 1e-4))))
            if al is not None:
                lip = x < 0.8
                C[lip] = np.minimum(C[lip], al) if xc > 0.8 else np.exp(np.log(C[lip]) * 0 + np.log(al))
            C = np.maximum(C, 1e-4)
            out[i] = np.exp((1 - w[i]) * np.log(np.maximum(areas[i], 1e-4)) + w[i] * np.log(C))
        return out
    return hook


SPACE = dict(xc=(0.0, 12.0), lc=(0.2, 3.0), lac=(np.log(1e-4), np.log(1.5)), lal=(np.log(0.05), np.log(4.0)), tr=(0.02, 0.08))
# the place of articulation is what makes the phone that phone: the search may change degree, length, lips and timing, not place
# (an unconstrained search made "f" out of breath noise through an open tract, R42 first pass). cm behind the lips; teeth ~2 cm.
PLACE = {**{p: (0.0, 0.6) for p in ('p', 'b', 'm', 'w')}, **{p: (0.0, 1.2) for p in ('f', 'v')},
         **{p: (1.5, 2.6) for p in ('th', 'dh')}, **{p: (2.0, 3.6) for p in ('t', 'd', 'n', 's', 'z', 'l')},
         **{p: (3.0, 5.0) for p in ('sh', 'zh', 'ch', 'jh', 'r')}, 'y': (4.0, 7.0), **{p: (6.0, 10.0) for p in ('k', 'g', 'ng')},
         'hh': (8.0, 16.0)}
OPEN_ONLY = {'hh': np.log(0.5)}         # /h/ has no oral constriction: its narrowest oral area stays >= 0.5 cm²


def search(p, n_rand=24, n_ref=20, seed=0):
    refs_ = load_refs(); r = refs_[p]
    seg = vcv('aa', p, r['dur'])
    rng = np.random.default_rng(seed)
    best = (np.inf, None); hist = []
    space = dict(SPACE); space['xc'] = PLACE[p]
    if p in OPEN_ONLY: space['lac'] = (OPEN_ONLY[p], SPACE['lac'][1])
    if PLACE[p][0] > 0.0: space['lal'] = (np.log(0.5), SPACE['lal'][1])   # not a lip sound: lips may round, not close (2nd pass)

    off = HB.LEAD - seg[0][0]; sfile = [(a + off, b + off, q) for a, b, q in seg]

    def evalq(q, fn='search_%s' % p):
        path, s = render_seg(seg, fn, shape_hook(sfile, 1, q['xc'], q['lc'], np.exp(q['lac']), np.exp(q['lal']), q['tr']))
        return dist(score_file(path, s, 1), r), s

    for i in range(n_rand):
        q = {k: rng.uniform(*v) for k, v in space.items()}
        d, s = evalq(q); hist.append((d, q, s))
        if d < best[0]: best = (d, q)
    step = {k: 0.25 * (v[1] - v[0]) for k, v in space.items()}
    for i in range(n_ref):
        k = list(space)[i % len(space)]
        for sgn in (+1, -1):
            q = dict(best[1]); q[k] = float(np.clip(q[k] + sgn * step[k], *space[k]))
            d, s = evalq(q); hist.append((d, q, s))
            if d < best[0]: best = (d, q); break
        else:
            step[k] *= 0.5
    # keep the best render for listening / reading
    evalq(best[1], 'best_%s' % p)
    return dict(best=best[0], q={k: float(v) for k, v in best[1].items()}, n=len(hist), p90=r['p90'])


def level(F):
    """mean level of a phone's features, dB re the vowels"""
    return float(10 * np.log10(np.mean(10 ** (F / 10))))


def report():
    refs_ = load_refs(); O = json.load(open(os.path.join(OUT, 'ours%s.json' % SFX)))
    S = {}
    for f in glob.glob(os.path.join(OUT, 'search_*.json')):
        S[os.path.basename(f)[7:-5]] = json.load(open(f))
    lines = ['%-4s %5s %6s %6s %6s %6s %6s | %6s %6s | %s' % ('ph', 'n', 'men90', 'alone', 'lines', 'shape', 'gap', 'lvl', 'men', 'verdict')]
    for p, r in sorted(refs_.items()):
        if r['n'] < 10:
            lines.append('%-4s %5d  no reference (fewer than 10 tokens)' % (p, r['n'])); continue
        o = O.get(p, {})
        iso = float(np.median(o['iso'])) if o.get('iso') else np.nan
        ln = float(np.median(o['line'])) if o.get('line') else np.nan
        sh = S.get(p, {}).get('best', np.nan)
        ok_i, ok_l = iso <= r['p90'], (np.isnan(ln) or ln <= r['p90'])
        if ok_i and ok_l: v = 'pass'
        elif ok_i: v = 'alone ok, fails in lines (context / joins)'
        else:
            v = 'fails'
            if p in S: v += ' -> ' + ('a simple shape passes: fix the plan' if sh <= r['p90'] else 'no simple shape passes: physics')
        # level of our isolated a-C-a (or vowel) vs the men's template
        ctx = ('%s_%s_%s' % ('aa', p, 'aa') if p not in HB.VOWELS else 'v_%s' % p) + SFX
        try:
            seg = vcv('aa', p, r['dur']) if p not in HB.VOWELS else [(0.0, 0.5, p)]
            off = HB.LEAD - seg[0][0]; sf = [(a + off, b + off, q) for a, b, q in seg]
            lv = level(score_file(os.path.join(OUT, ctx + '.wav'), sf, 1 if p not in HB.VOWELS else 0))
        except Exception:
            lv = np.nan
        lines.append('%-4s %5d %6.1f %6.1f %6.1f %6.1f %+6.1f | %6.0f %6.0f | %s' % (
            p, r['n'], r['p90'], iso, ln, sh, iso - r['p90'], lv, level(r['template']), v))
    return '\n'.join(lines)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'refs':
        o = refs(); print({p: (o[p]['n'], round(o[p]['p50'], 1), round(o[p]['p90'], 1)) for p in sorted(o)})
    elif cmd == 'ours':
        ours()
    elif cmd == 'search':
        for p in sys.argv[2:]:
            res = search(p); json.dump(res, open(os.path.join(OUT, 'search_%s.json' % p), 'w')); print(p, res, flush=True)
    elif cmd == 'report':
        print(report())
