"""Walls probe (runs/wp, after st4-b / st4-c): where does a voiced hold's sound leave our body, and do human wall values
keep the folds going? Nothing in the body changes: v2 is loaded from a patched copy (written to a scratch directory,
compiled without numba's cache), in which

  WP_SRC   0 all (as v2) | 1 lips only | 2 nostrils only | 3 all walls (tract + nose, as R37) | 4 pharynx walls only
           (tract cells 0 .. ncell/2) -- the radiated sound is the time derivative of the summed outflows, so the parts add
  WP_M     wall mass per unit area, g/cm^2 (v2: 3.0)
  WP_C     wall compliance per unit area, cm^3/dyn per cm^2 (v2: 1 / (3.0 (2 pi 30)^2) = 0.94e-5)

The subglottal walls keep their own values. V2_EXP / V2_EXPSEAL act as in v2.

    python3 wall_probe.py holds <tag> [n]      st4b_probe's table (b d g holds) on the patched body -> runs/wp/<tag>.json
    python3 wall_probe.py closed <tag>         the closed-tract resonance and B1 of a held aa (v2.impulse, lips shut / open)
"""
import os, sys, re, types, json, tempfile, importlib.util
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = int(os.environ.get('WP_SRC', '0'))


def patched_v2():
    s = open(os.path.join(HERE, 'v2.py')).read()
    s = s.replace('@nb.njit(cache=True', '@nb.njit(cache=False')
    m = float(os.environ.get('WP_M', '3.0'))
    k = 1.0 / float(os.environ['WP_C']) if 'WP_C' in os.environ else m * (2 * np.pi * 30.0) ** 2 * (3.0 / m) * (m / 3.0)
    if 'WP_C' not in os.environ: k = 3.0 * (2 * np.pi * 30.0) ** 2
    a = 'WALL_M, WALL_R = 3.0, 1375.0; WALL_K = WALL_M * (2 * np.pi * 30.0) ** 2'
    assert s.count(a) == 1
    s = s.replace(a, 'WALL_M, WALL_R = %r, 1375.0; WALL_K = %r' % (m, k))
    a = """        o_ = u[klip] + u[knos]
        if wrad:
            for c in range(nc):
                if cwall[c] == 1 and wm[c] == 0:
                    o_ += uw[c]"""
    assert s.count(a) == 1
    b = {0: a,
         1: '        o_ = u[klip]',
         2: '        o_ = u[knos]',
         3: """        o_ = 0.0
        for c in range(nc):
            if cwall[c] == 1 and wm[c] == 0:
                o_ += uw[c]""",
         4: """        o_ = 0.0
        for c in range(ncell // 2):
            if cwall[c] == 1 and wm[c] == 0:
                o_ += uw[c]"""}[SRC]
    s = s.replace(a, b)
    d = tempfile.mkdtemp(prefix='wp_'); fn = os.path.join(d, 'v2.py'); open(fn, 'w').write(s)
    sys.path.insert(0, HERE)
    spec = importlib.util.spec_from_file_location('v2', fn); mod = importlib.util.module_from_spec(spec)
    sys.modules['v2'] = mod; spec.loader.exec_module(mod)
    return mod, m, k


def holds(tag, n):
    v2, m, k = patched_v2()
    import st4b_probe as P, bench
    pick = []
    for f, i in bench.FULL:
        seg = P.HB.phrases(f)[i][2]
        if any(p in ('b', 'd', 'g') and b - a >= 0.04 for a, b, p in seg): pick.append((f, i))
    R = []
    for f, i in pick[:n]: R += P.one(f, i)
    os.makedirs(os.path.join(bench.RUNS, 'wp'), exist_ok=True)
    meta = dict(src=SRC, wall_m=m, wall_k=k, wall_c=1 / k, exp=os.environ.get('V2_EXP', '1'), expseal=os.environ.get('V2_EXPSEAL', '0'))
    json.dump(dict(meta=meta, holds=R), open(os.path.join(bench.RUNS, 'wp', tag + '.json'), 'w'), indent=1)
    print('%s %s: %d holds' % (tag, meta, len(R)))
    for j, (u, w) in enumerate(P.WIN):
        g = [r for r in R if 'ac%d' % j in r]
        print('  %2.0f-%s ms: AC %.2f (< 0.2: %2d of %2d)  level %+6.1f dB re the vowels (all paths)' % (
            1000 * u, 'end' if w is None else '%.0f' % (1000 * w), np.median([r['ac%d' % j] for r in g]),
            sum(r['ac%d' % j] < 0.2 for r in g), len(g), np.median([r['db%d' % j] for r in g])))


def closed(tag):
    """the walls' own resonance with the tract shut (lips and nose closed: Fant's 150-200 Hz) and B1 of aa"""
    v2, m, k = patched_v2()
    print('%s: wall m %.2f g/cm2, compliance %.2e cm3/dyn/cm2, resonance per unit area %.0f Hz' % (tag, m, 1 / k, np.sqrt(k / m) / 2 / np.pi))


if __name__ == '__main__':
    if sys.argv[1] == 'holds': holds(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12)
    elif sys.argv[1] == 'closed': closed(sys.argv[2])
