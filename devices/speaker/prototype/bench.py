"""The scoreboard (stage 0, 2026-11-10): one command from a body setting to a table of numbers against the men.

    python3 bench.py run <tag> [--fast] [--women] [--songs 05,11] [--set NAME=VALUE ...] [--jobs 2] [--atlas] [--force]
    python3 bench.py board <tag>            scoreboard from an existing hb_<tag>_table.json (how the R43 baseline was made)
    python3 bench.py diff <tag A> <tag B>   B against A on the phrases both have
    python3 bench.py baseline [<tag>]       show / set the baseline every run is compared with

run: v2 sings the men's phrases (human_bench.render: their phones, times, pitch) with body.json + the --set overrides,
then per phone the distance to the man, man vs man, the recognizer (if torch is installed), and with --atlas (always in
a full run) every sound alone against the six men's range (atlas.ours). Everything goes to research/runs/<tag>/:
scoreboard.json (numbers + the settings in force + the commit), table.json (per phone), diff.txt (against the baseline).
Fast = 8 phrases, two per song, chosen to hold every weak sound (a few minutes); full = the 64 of R41.
"""
import cfg
import os, re, sys, json, subprocess, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REN = os.path.join(HERE, '..', 'renders')
RUNS = os.path.join(HERE, '..', 'research', 'runs')
FILES = ['JLEE_sing_05', 'VKOW_sing_05', 'JLEE_sing_11', 'VKOW_sing_11', 'JLEE_sing_15', 'JTAN_sing_15', 'JTAN_sing_20', 'VKOW_sing_20']
FULL = [(f, i) for f in FILES for i in range(8)]
FAST = [('JLEE_sing_05', 1), ('VKOW_sing_05', 3), ('JLEE_sing_11', 7), ('VKOW_sing_11', 3),
        ('JTAN_sing_15', 6), ('JLEE_sing_15', 3), ('JTAN_sing_20', 5), ('VKOW_sing_20', 7)]
# plan step 1b: the same songs and phrase numbers sung by the NUS women (JLEE -> PMAR, VKOW -> MPOL, JTAN -> NJAT, and
# MPOL for VKOW on song 20); `run --women` renders them with V2_BODY=female (a woman's body by anatomy, no refit)
FILES_W = ['PMAR_sing_05', 'MPOL_sing_05', 'PMAR_sing_11', 'MPOL_sing_11', 'PMAR_sing_15', 'NJAT_sing_15', 'NJAT_sing_20', 'MPOL_sing_20']
FULL_W = [(f, i) for f in FILES_W for i in range(8)]
FAST_W = [('PMAR_sing_05', 1), ('MPOL_sing_05', 3), ('PMAR_sing_11', 7), ('MPOL_sing_11', 3),
          ('NJAT_sing_15', 6), ('PMAR_sing_15', 3), ('NJAT_sing_20', 5), ('MPOL_sing_20', 7)]
FIT_SONGS, TEST_SONGS = ('05', '11'), ('15', '20')      # anything fitted uses the first two songs; the other two judge it
CLASSES = ('vowel', 'stop', 'fricative', 'nasal', 'liquid/glide')


def fn_of(f, i, tag): return 'hb_%s_p%02d_%s' % (f, i, tag)


def render_all(tag, phrases, env, jobs=2, force=False):
    from concurrent.futures import ThreadPoolExecutor
    todo = [(f, i) for f, i in phrases if force or not (os.path.exists(os.path.join(REN, fn_of(f, i, tag) + '.wav'))
                                                           and os.path.exists(os.path.join(REN, fn_of(f, i, tag) + '.json')))]
    def one(fi):
        t0 = time.time()
        r = subprocess.run([sys.executable, os.path.join(HERE, 'human_bench.py'), 'render', fi[0], str(fi[1]), tag],
                           env=env, cwd=HERE, capture_output=True, text=True)
        ok = r.returncode == 0
        print('  %s p%02d %s %.0f s' % (fi[0], fi[1], 'ok' if ok else 'FAILED: ' + r.stderr.strip().splitlines()[-1][:120], time.time() - t0), flush=True)
        return ok
    if todo:
        one(todo[0])                                       # alone first: numba compiles and caches once
        with ThreadPoolExecutor(jobs) as ex: list(ex.map(one, todo[1:]))
    return len(todo)


def nonfinite(tag, phrases):
    """plan revision 7 (d): the renders of a row that were not finite (each render's JSON `health`): [(phrase, t s)]"""
    out = []
    for f, i in phrases:
        p = os.path.join(REN, fn_of(f, i, tag) + '.json')
        if not os.path.exists(p): continue
        t = (json.load(open(p)).get('health') or {}).get('nonfinite_at')
        if t is not None: out.append(('%s p%02d' % (f, i), round(float(t), 3)))
    return out


def table(tag, phrases):
    import human_bench as HB
    rows = []
    for f, i in phrases:
        fn = fn_of(f, i, tag)
        try:
            r = HB.compare(fn)
        except Exception as e:
            print('  skip', fn, repr(e)[:100]); continue
        for w in r['rows']: w['fn'] = fn
        rows += r['rows']
    return rows


def _stat(rows):
    if not rows: return None
    g = lambda k: float(np.median([w[k] for w in rows]))
    def rt(k):
        v = [w[k] for w in rows if w.get(k) is not None]
        return round(100 * float(np.mean(v)), 1) if v else None
    return dict(n=len(rows), ours=round(g('ours_man1'), 2), man=round(g('man2_man1'), 2), gap=round(g('ours_man1') - g('man2_man1'), 2),
                peak_ours=round(g('pk_ours_man1'), 2), peak_man=round(g('pk_man2_man1'), 2), heard_ours=rt('right_o'), heard_man=rt('right_m1'))


def scoreboard(rows):
    import human_bench as HB
    ph = {}
    for w in rows: ph.setdefault(w['ph'], []).append(w)
    song = lambda w: w['fn'].split('_')[3]
    return dict(all=_stat(rows), fit_songs=_stat([w for w in rows if song(w) in FIT_SONGS]),
                test_songs=_stat([w for w in rows if song(w) in TEST_SONGS]),
                classes={c: _stat([w for w in rows if HB.CLASS.get(w['ph']) == c]) for c in CLASSES},
                phones={p: _stat(r) for p, r in sorted(ph.items())})


def atlas_board(tag, env):
    """every sound alone (a-C-a, i-C-i, u-C-u; vowels held) against the six men's range: atlas.ours in its own process"""
    e = dict(env, ATLAS_TAG=tag, HB_TAG=tag)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'atlas.py'), 'ours'], env=e, cwd=HERE, capture_output=True, text=True)
    if r.returncode: print('  atlas FAILED:', r.stderr.strip().splitlines()[-1][:160]); return None
    return atlas_read(tag)


def atlas_read(tag):
    refs = np.load(os.path.join(REN, 'atlas', 'refs.npy'), allow_pickle=True).item()
    p = os.path.join(REN, 'atlas', 'ours_%s.json' % tag if tag else 'ours.json')
    if not os.path.exists(p): return None
    O = json.load(open(p)); out = {}
    for ph, o in sorted(O.items()):
        iso = float(np.median(o['iso'])); ln = float(np.median(o['line'])) if o.get('line') else None
        p90 = float(refs[ph]['p90'])
        out[ph] = dict(alone=round(iso, 2), lines=None if ln is None else round(ln, 2), men_p90=round(p90, 2),
                       verdict='pass' if iso <= p90 and (ln is None or ln <= p90) else ('fails in lines' if iso <= p90 else 'fails alone'))
    return out


def write(tag, rows, board, atl, sets, phrases, kind, bad=None):
    d = os.path.join(RUNS, tag); os.makedirs(d, exist_ok=True)
    try: commit = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except Exception: commit = ''
    S = dict(tag=tag, kind=kind, date=time.strftime('%Y-%m-%d %H:%M'), commit=commit, phrases=[fn_of(f, i, '')[:-1] for f, i in phrases],
             settings=sets, bench=board, atlas=atl, nonfinite=bad)
    json.dump(S, open(os.path.join(d, 'scoreboard.json'), 'w'), indent=1)
    json.dump(rows, open(os.path.join(d, 'table.json'), 'w'))
    return S


def load(tag):
    return json.load(open(os.path.join(RUNS, tag, 'scoreboard.json'))), json.load(open(os.path.join(RUNS, tag, 'table.json')))


def phrase_of(fn): return re.match(r'(hb_.+_p\d\d)_', fn).group(1)          # a tag may hold '_' itself


def key(w): return (phrase_of(w['fn']), w['t'], w['ph'])


def diff(a, b):
    """run b against run a, on the phones both have (same phrase, same phone)"""
    Sa, Ra = load(a); Sb, Rb = load(b)
    ka = {key(w): w for w in Ra}; kb = {key(w): w for w in Rb}
    common = sorted(set(ka) & set(kb))
    A = scoreboard([ka[k] for k in common]); B = scoreboard([kb[k] for k in common])
    nf_ = lambda S: '' if not S.get('nonfinite') else ' [%d NON-FINITE]' % len(S['nonfinite'])
    L = ['%s%s -> %s%s   %d phones in %d phrases (common)' % (a, nf_(Sa), b, nf_(Sb), len(common), len({k[0] for k in common})),
         '%-14s %5s  %6s %6s %6s   %6s %6s   %s' % ('', 'n', 'ours A', 'ours B', 'change', 'gap A', 'gap B', 'heard right A -> B')]
    def line(lab, x, y):
        if not x or not y: return None
        h = '' if x['heard_ours'] is None or y['heard_ours'] is None else '%3.0f%% -> %3.0f%%' % (x['heard_ours'], y['heard_ours'])
        return '%-14s %5d  %6.1f %6.1f %+6.2f   %+6.1f %+6.1f   %s' % (lab, x['n'], x['ours'], y['ours'], y['ours'] - x['ours'], x['gap'], y['gap'], h)
    L.append(line('ALL', A['all'], B['all']))
    L.append(line('fit songs', A['fit_songs'], B['fit_songs'])); L.append(line('test songs', A['test_songs'], B['test_songs']))
    for c in CLASSES: L.append(line(c, A['classes'][c], B['classes'][c]))
    ch = sorted(((B['phones'][p]['ours'] - A['phones'][p]['ours'], p) for p in A['phones'] if A['phones'][p]['n'] >= 3), key=lambda t: t[0])
    moved = [t for t in ch if abs(t[0]) >= 0.3]
    L.append('-- sounds that moved by 0.3 dB or more (n >= 3): %d better, %d worse' % (sum(t[0] < 0 for t in moved), sum(t[0] > 0 for t in moved)))
    for d_, p in moved: L.append(line(p, A['phones'][p], B['phones'][p]))
    if Sa.get('atlas') and Sb.get('atlas'):
        cnt = lambda S: {v: sum(1 for x in S['atlas'].values() if x['verdict'] == v) for v in ('pass', 'fails in lines', 'fails alone')}
        L.append('-- atlas (sounds alone vs the men): A %s   B %s' % (cnt(Sa), cnt(Sb)))
        for p in sorted(Sb['atlas']):
            x, y = Sa['atlas'].get(p), Sb['atlas'][p]
            if x and (abs(x['alone'] - y['alone']) >= 0.3 or x['verdict'] != y['verdict']):
                L.append('  %-4s alone %5.1f -> %5.1f (men p90 %4.1f)  %s -> %s' % (p, x['alone'], y['alone'], y['men_p90'], x['verdict'], y['verdict']))
    sa, sb = Sa.get('settings', {}), Sb.get('settings', {})
    for k in sorted(set(sa) | set(sb)):
        if sa.get(k, {}).get('value') != sb.get(k, {}).get('value'):
            L.append('setting %s: %s -> %s' % (k, sa.get(k, {}).get('value', '(default)'), sb.get(k, {}).get('value', '(default)')))
    return '\n'.join(x for x in L if x)


def baseline():
    p = os.path.join(RUNS, 'BASELINE')
    return open(p).read().strip() if os.path.exists(p) else None


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'run':
        tag = sys.argv[2]; args = sys.argv[3:]
        fast = '--fast' in args; force = '--force' in args
        jobs = int(args[args.index('--jobs') + 1]) if '--jobs' in args else 2
        env = dict(os.environ); women = '--women' in args
        if women: env['V2_BODY'] = 'female'
        for i, a in enumerate(args):
            if a == '--set': k, v = args[i + 1].split('=', 1); env[k] = v
        sets = {k: dict(value=v, source='body.json' if str(cfg.BODY.get(k, {}).get('value')) == v else 'run')
                for k, v in sorted(env.items()) if k.startswith(('SPEAKER_', 'V2_', 'HB_PITCHFIX', 'HB_RELTOK'))}
        phrases = (FAST_W if fast else FULL_W) if women else (FAST if fast else FULL)
        if '--songs' in args:          # e.g. --songs 05,11: a fit on the fit songs alone (3b-3's k)
            keep = args[args.index('--songs') + 1].split(','); phrases = [(f, i) for f, i in phrases if f.split('_')[2] in keep]
        t0 = time.time(); n = render_all(tag, phrases, env, jobs, force)
        print('rendered %d phrases in %.0f s' % (n, time.time() - t0), flush=True)
        bad = nonfinite(tag, phrases)
        rows = table(tag, phrases)
        atl = atlas_board(tag, env) if not women and ('--atlas' in args or (not fast and '--no-atlas' not in args)) else None
        kind = ('fast' if fast else 'full') + (' -- NON-FINITE renders: %d' % len(bad) if bad else '')
        write(tag, rows, scoreboard(rows), atl, sets, phrases, kind, bad)
        b = baseline()
        if b and b != tag and not women:
            txt = diff(b, tag); open(os.path.join(RUNS, tag, 'diff.txt'), 'w').write(txt + '\n'); print(txt)
        print('non-finite renders: %d of %d%s' % (len(bad), len(phrases), ''.join('\n  NON-FINITE %s at %.3f s (written as silence)' % b for b in bad)))
        print('total %.0f s -> research/runs/%s/' % (time.time() - t0, tag))
    elif cmd == 'measure':        # measure <render tag> <record tag>: the scoreboard of existing renders, measured again
        import human_bench as HB    # (e.g. HB_ROOM=1 HB_EAR=0 bench.py measure r41 r41_room); nothing is rendered
        src, tag = sys.argv[2], sys.argv[3]
        ph = [(f, i) for f, i in FULL if os.path.exists(os.path.join(REN, fn_of(f, i, src) + '.json'))]
        rows = table(src, ph)
        sets = dict(cfg.settings(), HB_ROOM=dict(value=os.environ.get('HB_ROOM', '0'), source='run'), renders=dict(value=src, source='run'))
        S = write(tag, rows, scoreboard(rows), None, sets, ph, 'measure of %s renders (%d phrases)' % (src, len(ph)))
        print(json.dumps(S['bench']['all'])); print(json.dumps(S['bench']['classes']))
    elif cmd == 'board':
        tag = sys.argv[2]
        rows = json.load(open(os.path.join(REN, 'hb_%s_table.json' % tag)))
        sets = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
        S = write(tag, rows, scoreboard(rows), atlas_read(tag), sets, FULL, 'full (from the stored table)')
        print(json.dumps(S['bench']['all']), json.dumps(S['bench']['classes']))
    elif cmd == 'diff':
        print(diff(sys.argv[2], sys.argv[3]))
    elif cmd == 'baseline':
        if len(sys.argv) > 2: open(os.path.join(RUNS, 'BASELINE'), 'w').write(sys.argv[2] + '\n')
        print('baseline:', baseline())
