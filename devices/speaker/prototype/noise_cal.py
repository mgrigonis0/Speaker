"""Stage 1 (2026-11-10): v2's noise sources against the men, sounds alone. research/runs/stage1/note.md

    python3 noise_cal.py refs                 templates of the fit men (KENN SAMF ZHIY) and the test men (JLEE JTAN VKOW)
    python3 noise_cal.py diag [phones...]     each source switched off in turn: level and distance of every noise sound alone
    python3 noise_cal.py fit                  joint fit of the declared gains on the fit men's templates
    python3 noise_cal.py judge NAME=VALUE...  given gains against both groups

Sounds are sung a-C-a, i-C-i, u-C-u as in atlas.py (consonant at the men's median length, 147 Hz). The gains are passed to
v2 in-process (v2.JETG, v2.JAQ, v2.ASPG, v2.JEX are read at each synth call), so one process renders every candidate.
"""
import cfg
import os, sys, json, glob
import numpy as np
import human_bench as HB, atlas as AT

FIT, TEST = ('KENN', 'SAMF', 'ZHIY'), ('JLEE', 'JTAN', 'VKOW')
CACHE = os.environ.get('NC_CACHE', '/home/claude/data/noise_cal'); os.makedirs(CACHE, exist_ok=True)
REF = os.path.join(AT.OUT, 'refs_groups.npy')
NOISE = ('f', 'th', 's', 'sh', 'hh', 'v', 'dh', 'z', 't', 'k', 'p', 'ch', 'jh')
CTX = AT.CTX


def refs():
    """per group of men: template (median over tokens) and each token's distance to it (p50 / p90), per phone"""
    R = {}
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]; man = name.split('_')[0]
        if man not in FIT + TEST: continue
        seg = [(a, b, p) for a, b, p in HB.labels(name) if p not in ('sil', 'sp') and b - a >= 0.02]
        sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
        for (p, F), (a, b, _) in zip(AT.feats_of(x, sr, seg), seg):
            R.setdefault(p, []).append((man, F, b - a))
        print(name, flush=True)
    out = {}
    for g, men in (('fit', FIT), ('test', TEST)):
        out[g] = {}
        for p, toks in R.items():
            T = [t for t in toks if t[0] in men]
            if len(T) < 10: continue
            F = np.stack([t[1] for t in T]); tpl = np.median(F, 0)
            # spread: each man's tokens against the template of the group's other men
            d = []
            for m in men:
                mine = np.array([t[0] == m for t in T])
                if mine.sum() and (~mine).sum():
                    d += list(np.mean(np.abs(F[mine] - np.median(F[~mine], 0)), (1, 2)))
            out[g][p] = dict(n=len(T), template=tpl, p50=float(np.median(d)), p90=float(np.percentile(d, 90)),
                             dur=float(np.median([t[2] for t in T])))
    np.save(REF, out, allow_pickle=True)
    return out


def load():
    return np.load(REF, allow_pickle=True).item()


def level(F, lo=0, hi=40):
    return float(10 * np.log10(np.mean(10 ** (F[:, lo:hi] / 10))))


def sing(p, v, dur, gains, tag='nc'):
    """v2 sings v-p-v with the given gains -> the consonant's features (8 x 40, dB re the file's vowels)"""
    import v2
    old = (v2.JETG, v2.JAQ, v2.ASPG, getattr(v2, 'JEX', None))
    v2.JETG, v2.JAQ, v2.ASPG = gains.get('JET', old[0]), gains.get('JAQ', old[1]), gains.get('ASP', old[2])
    if old[3] is not None: v2.JEX = gains.get('JEX', old[3])
    save_out = AT.OUT; AT.OUT = CACHE
    try:
        path, s = AT.render_seg(AT.vcv(v, p, dur), '%s_%s_%s_%s_%d' % (tag, v, p, v, os.getpid()))
        F = AT.score_file(path, s, 1)
    finally:
        AT.OUT = save_out; v2.JETG, v2.JAQ, v2.ASPG = old[:3]
        if old[3] is not None: v2.JEX = old[3]
    return F


def grade(gains, phones, R, ctx=CTX):
    """-> {phone: (median distance to the template over contexts, level of ours, level of the template, p90)}"""
    out = {}
    for p in phones:
        if p not in R: continue
        Fs = [sing(p, v, R[p]['dur'], gains) for v in ctx]
        out[p] = (float(np.median([AT.dist(F, R[p]) for F in Fs])), float(np.median([level(F) for F in Fs])),
                  level(R[p]['template']), R[p]['p90'], Fs)
    return out


def _one(a):
    p, gains, grp = a
    R = load()[grp]
    Fs = [sing(p, v, R[p]['dur'], gains) for v in CTX]
    return (float(np.median([AT.dist(F, R[p]) for F in Fs])), float(np.median([level(F) for F in Fs])), level(R[p]['template']), R[p]['p90'])


def show(title, G):
    print(title)
    for p, (d, lv, lm, p90, Fs) in G.items():
        hi = float(np.median([level(F, 28, 40) for F in Fs]))
        print('  %-3s dist %5.1f (p90 %4.1f) %s  level %6.1f (men %6.1f)  top bands %6.1f' % (p, d, p90, 'pass' if d <= p90 else '    ', lv, lm, hi), flush=True)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'refs':
        o = refs(); print({g: {p: (v['n'], round(v['p90'], 1)) for p, v in sorted(o[g].items())} for g in o})
    elif cmd == 'diag':
        import v2
        R = load()['fit']; ph = sys.argv[2:] or NOISE; ctx = ('aa',)
        base = dict(JET=v2.JETG, JAQ=v2.JAQ, ASP=v2.ASPG)
        res = {}
        for name, g in (('all on', {}), ('teeth dipole off', dict(JET=0.0)), ('free jet off', dict(JAQ=0.0)), ('aspiration off', dict(ASP=0.0))):
            G = grade(dict(base, **g), ph, R, ctx); show(name, G); res[name] = {p: G[p][:4] for p in G}
        json.dump(res, open(os.path.join(HB.HERE, '..', 'research', 'runs', 'stage1', 'diag.json'), 'w'), indent=1)
    elif cmd == 'scan':            # scan GAIN v1,v2,... phones...   (fit men, three contexts)
        import v2
        R = load()['fit']; gname = sys.argv[2]; vals = [float(x) for x in sys.argv[3].split(',')]; ph = sys.argv[4:]
        base = dict(JET=v2.JETG, JAQ=v2.JAQ, ASP=v2.ASPG)
        for kv in os.environ.get('NC_BASE', '').split():
            k, v = kv.split('='); base[k] = float(v)
        for x in vals:
            show('%s = %g' % (gname, x), grade(dict(base, **{gname: x}), ph, R))
    elif cmd == 'fit':
        # joint fit of the three source gains on the fit men's templates: coordinate search in log steps, two workers
        from multiprocessing import Pool
        ph = ('f', 'th', 's', 'sh', 'hh', 'z', 'v', 'dh', 'ch', 'jh')
        BOUNDS = dict(JET=(0.05, 3.0), JAQ=(0.05, 10.0), ASP=(0.3, 30.0))
        g = dict(JET=0.5, JAQ=0.7, ASP=4.0)
        for kv in sys.argv[2:]:
            k, v = kv.split('='); g[k] = float(v)
        log = open(os.path.join(HB.HERE, '..', 'research', 'runs', 'stage1', 'fit_log.txt'), 'a')
        seen = {}

        def cost(gg, pool):
            key = tuple(round(gg[k], 4) for k in sorted(gg))
            if key not in seen:
                res = pool.map(_one, [(p, gg, 'fit') for p in ph])
                c = float(np.mean([d / p90 for d, lv, lm, p90 in res]))
                seen[key] = c
                line = '%s cost %.3f | %s' % (' '.join('%s=%.3g' % (k, gg[k]) for k in sorted(gg)), c,
                                             ' '.join('%s %.1f/%.1f' % (p, r[0], r[3]) for p, r in zip(ph, res)))
                print(line, flush=True); log.write(line + '\n'); log.flush()
            return seen[key]
        with Pool(2) as pool:
            best = cost(g, pool)
            for step in (2.0, 1.4, 1.2):
                moved = True
                while moved:
                    moved = False
                    for k in ('JET', 'JAQ', 'ASP'):
                        for f in (step, 1 / step):
                            gg = dict(g); gg[k] = float(np.clip(g[k] * f, *BOUNDS[k]))
                            if gg[k] == g[k]: continue
                            c = cost(gg, pool)
                            if c < best - 0.003:
                                best, g, moved = c, gg, True; break
            print('BEST', g, 'cost %.3f' % best, 'at a bound: %s' % [k for k in g if g[k] in BOUNDS[k]], flush=True)
            log.write('BEST %s cost %.3f\n' % (json.dumps(g), best))
    elif cmd == 'judge':
        g = {}
        for kv in sys.argv[2:]:
            k, v = kv.split('='); g[k] = float(v)
        Rall = load(); out = {}
        for grp in ('fit', 'test'):
            G = grade(g, NOISE, Rall[grp]); show('%s men, %s' % (grp, g), G); out[grp] = {p: G[p][:4] for p in G}
        json.dump(dict(gains=g, result=out), open(os.path.join(HB.HERE, '..', 'research', 'runs', 'stage1', 'judge_%s.json' % '_'.join('%s%g' % kv for kv in sorted(g.items()))), 'w'), indent=1)
