"""S2 after batch st4-a (plan revision 9, runs/s9): the clock, the closure's path into the wall, the control rate.

Everything here is patched in memory; nothing in the body or the bench is touched (the rows are bench.py's own tools on
renders made through human_bench.render with the patches below).

  python3 s9_probe.py lag                         the sound's clock against the plan's (one phrase, with and without)
  python3 s9_probe.py plan [--women]              st4_probe's closing table for every variant (nothing rendered)
  python3 s9_probe.py run <tag> [--women] [--songs 05,11]    render the 64 with the variant in the environment, then the
                                                  scoreboard, the stop edges and the diff against the baseline
  python3 s9_probe.py render <file> <idx> <tag>   one phrase (run's worker)
  python3 s9_probe.py edge <tag> [<tag> ...]      the stops' 3-8 kHz level per ms around the label onset / end, per stop
  python3 s9_probe.py tokens <tagA> <tagB>        the stop edges per token, B against A

The variant (environment):
  S9_CLOCK=1   v2.synth is told the plan's frame rate. As called by every caller it takes its default, cps = 100, while
               the plan is built at v2.CPS = 100.227 (1760 samples): the sound runs 0.227 % behind the plan.
  S9_VT=1      st4-a as coded (SPEAKER_VTGT=1): a stop's target moved out along its direction, contact at share 0.5
  S9_VT=2      the same command, but the body stops at its target (the wall): the path share is min(e x ext, 1). The
               whole posture no longer travels twice as far; the approach takes 0.28 of the gesture time for its
               10-90 % (the EMA's 40-50 ms become 22-28)
  S9_VT=3      as 2, and the gesture time stretched so that the 10-90 % of the path the body does travel takes the
               measured time (min-jerk: tau(0.9 / ext) - tau(0.1 / ext) of the time, against 0.507): no new number
  S9_X=4       control frames 4 times finer (2.5 ms); needs S9_CLOCK=1
  S9_EXP=1     the active expansion of voiced obstruents (v2.synth, R39) switched on without a step in its rate: its
               target (a step at the label's onset and end) smoothed by a 20 ms raised cosine. PROBE ONLY (20 ms is
               hand-picked to test the cause, not a design)
"""
import os, sys, json, time, inspect, subprocess
import numpy as np
import cfg  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
CLOCK = os.environ.get('S9_CLOCK', '0') == '1'
VT = int(os.environ.get('S9_VT', '0'))
X = int(os.environ.get('S9_X', '1'))
EXP = os.environ.get('S9_EXP', '0') == '1'
if VT: os.environ['SPEAKER_VTGT'] = '1'
import bench, human_bench as HB, score as SC, v2          # noqa: E402

OUT = os.path.join(bench.RUNS, 's9'); os.makedirs(OUT, exist_ok=True)
STOPS = ('b', 'd', 'g', 'p', 't', 'k')


def patch():
    """the variant, in memory"""
    if X > 1:
        assert CLOCK, 'finer frames need the clock'
        v2.CPS = v2.CPS * X; SC.F1_STEP = SC.F1_STEP * X          # F1 still read every 50 ms
    if EXP:
        src = inspect.getsource(v2.synth)
        a = 'al = 1 - np.exp(-1 / (EXPT * FS)); ve = lfilter([al], [1, -(1 - al)], tgt)'
        assert src.count(a) == 1
        src = src.replace(a, '_w = np.hanning(int(0.02 * FS)); tgt = np.convolve(tgt, _w / _w.sum(), "same"); ' + a)
        exec(compile(src, 's9_synth', 'exec'), v2.__dict__)
    if CLOCK:
        real = v2.synth
        v2.synth = lambda *a, **k: real(*a, **dict(k, cps=v2.CPS))
    if VT >= 2 and 'min(e * ov_ext[j], 1.0)' in inspect.getsource(SC.build):
        # plan revision 9: score.py now holds S9_VT=3 as SPEAKER_VTGT=1; S9_VT=2 (no time stretch) is not reproducible
        assert VT == 3, 'S9_VT=2 predates revision 9: check out the commit before it'
    elif VT >= 2:
        src = inspect.getsource(SC.build)
        a = 'x[i] = x[i] + (tgt - x[i]) * (e * ov_ext[j])'
        assert src.count(a) == 1
        src = src.replace(a, 'x[i] = x[i] + (tgt - x[i]) * min(e * ov_ext[j], 1.0)')
        if VT == 3:
            b = 'ss = np.linspace(0, 1, 2001); mj_ = SV.minjerk(ss)'
            assert src.count(b) == 1
            src = src.replace(b, b + '\n                if ext > 1.0:\n'
                              '                    _s = 0.507 / (ss[np.searchsorted(mj_, 0.9 / ext)] - ss[np.searchsorted(mj_, 0.1 / ext)])\n'
                              '                    tin = tin * _s; tout = tout * _s')
        exec(compile(src, 's9_build', 'exec'), SC.__dict__)


def variant():
    return dict(S9_CLOCK=int(CLOCK), S9_VT=VT, S9_X=X, S9_EXP=int(EXP))


# ------------------------------------------------------------------ run: the bench's own table on patched renders
def run(tag, women, songs=None, jobs=2):
    env = dict(os.environ)
    if women: env['V2_BODY'] = 'female'
    phrases = bench.FULL_W if women else bench.FULL
    if songs: phrases = [(f, i) for f, i in phrases if f.split('_')[2] in songs]
    todo = [(f, i) for f, i in phrases if not os.path.exists(os.path.join(bench.REN, bench.fn_of(f, i, tag) + '.json'))]
    def one(fi):
        t0 = time.time()
        r = subprocess.run([sys.executable, os.path.join(HERE, 's9_probe.py'), 'render', fi[0], str(fi[1]), tag], env=env, cwd=HERE,
                           capture_output=True, text=True)
        if r.returncode: print('  FAILED %s p%02d: %s' % (fi[0], fi[1], r.stderr.strip().splitlines()[-1][:160]), flush=True)
        return time.time() - t0
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time()
    with ThreadPoolExecutor(jobs) as ex: list(ex.map(one, todo))
    bad = bench.nonfinite(tag, phrases); rows = bench.table(tag, phrases)
    sets = {k: dict(value=v, source='body.json' if str(cfg.BODY.get(k, {}).get('value')) == v else 'run')
            for k, v in sorted(env.items()) if k.startswith(('SPEAKER_', 'V2_', 'HB_PITCHFIX', 'S9_'))}
    S = bench.write(tag, rows, bench.scoreboard(rows), None, sets, phrases, 's9 probe, %d phrases%s' % (len(phrases), ' -- NON-FINITE: %d' % len(bad) if bad else ''), bad)
    b = S['bench']
    print('%s: rendered %d in %.0f s; all %.2f gap %+.2f | fit %.2f test %.2f | %s | non-finite %d' % (
        tag, len(todo), time.time() - t0, b['all']['ours'], b['all']['gap'], b['fit_songs']['ours'] if b['fit_songs'] else np.nan,
        b['test_songs']['ours'] if b['test_songs'] else np.nan, ' '.join('%s %.2f' % (c[:5], b['classes'][c]['ours']) for c in bench.CLASSES), len(bad)))


# ------------------------------------------------------------------ lag: the sound's clock
def lag(name='VKOW_sing_05', idx=4):
    """the narrowest glottal... no: the tract. One phrase rendered twice (clock off / on, one pass each, same command); the
    3-8 kHz envelope of the two cross-correlated in 1 s windows: the lag grows with the time if the clock is off."""
    from scipy.signal import butter, sosfiltfilt, correlate
    out = {}
    os.environ['SPEAKER_EAR_N'] = '0'; os.environ['HB_PITCHFIX'] = '0'
    for c in (0, 1):
        r = subprocess.run([sys.executable, os.path.join(HERE, 's9_probe.py'), 'render', name, str(idx), 's9lag%d' % c],
                           env=dict(os.environ, S9_CLOCK=str(c), S9_VT='0', S9_X='1'), cwd=HERE, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-400:]
        sr, x = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_s9lag%d.wav' % (name, idx, c)))
        e = sosfiltfilt(butter(4, [300, 8000], 'band', fs=sr, output='sos'), x) ** 2
        k = int(0.002 * sr); out[c] = np.convolve(e, np.ones(k) / k, 'same');
    n = min(len(out[0]), len(out[1])); res = []
    for a in np.arange(0.5, n / sr - 1.0, 0.5):
        i0, i1 = int(a * sr), int((a + 1.0) * sr)
        u, w = np.log(out[0][i0:i1] + 1e-9), np.log(out[1][i0:i1] + 1e-9); u -= u.mean(); w -= w.mean()
        m = int(0.03 * sr); cc = [float(np.dot(u[m + s:len(u) - m + s], w[m:len(w) - m])) for s in range(-m, m + 1)]
        res.append((a + 0.5, 1000.0 * (int(np.argmax(cc)) - m) / sr))
    print('window centre (s)   lag of the sound as rendered behind the clocked one (ms)   0.227 %% of the time (ms)')
    for t, l in res: print('   %5.2f   %+6.2f   %+6.2f' % (t, l, 2.2727 * t))
    json.dump(dict(phrase='%s p%02d' % (name, idx), rows=res), open(os.path.join(OUT, 'lag.json'), 'w'))


# ------------------------------------------------------------------ plan: the closing table per variant
def plan(women):
    import st4_probe as ST
    phrases = bench.FULL_W if women else bench.FULL
    R = []
    for f, i in phrases:
        art = ST.build(f, i, v2.CPS)
        R += [dict(r, file=f, phrase=i) for r in ST.measure(art, v2.CPS)]
    S = ST.summary(R)
    json.dump(dict(variant=variant(), summary=S, tokens=R), open(os.path.join(OUT, 'plan%s_c%d_v%d_x%d.json' % ('_women' if women else '', CLOCK, VT, X)), 'w'), indent=1)
    print('variant %s%s  (ms at 0.01-0.10 cm² before contact / after release; contact - label onset, release - label end; rate at contact / peak)' % (variant(), ' women' if women else ''))
    for ph in STOPS + ('all',):
        o = S.get(ph)
        if o: print('  %-4s n %3d  close %5.1f  open %5.1f  contact %+5.1f  release %+5.1f  ratio %.2f  (not closed %d)' % (
            ph, o['n'], o['close_narrow'], o['open_narrow'], o['contact_ms'], o['release_ms'], o['close_ratio'], o['not_closed']))


# ------------------------------------------------------------------ edge: the stops' 3-8 kHz level per ms around the label
def edge_profiles(tag, phrases, who='ours'):
    """per stop token: 3-8 kHz power (dB re the file's vowels, 2 ms boxcar) from -40 to +60 ms around the label onset and
    around the label end. who: 'ours' or 'man'"""
    from scipy.signal import butter, sosfiltfilt
    P = []
    for f, i in phrases:
        fn = bench.fn_of(f, i, tag); J = json.load(open(os.path.join(HB.REN, fn + '.json'))); HB.ensure_files(fn, J)
        seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        sr, x = HB.read_wav(os.path.join(HB.REN, (fn if who == 'ours' else 'hb_%s_p%02d_man' % (f, i)) + '.wav'))
        hf = sosfiltfilt(butter(4, [3000, 8000], 'band', fs=sr, output='sos'), x) ** 2
        lf = sosfiltfilt(butter(4, [100, 5000], 'band', fs=sr, output='sos'), x) ** 2
        vv = np.median([np.mean(lf[int(a * sr):int(b * sr)]) for a, b, p in seg if p in HB.VOWELS])
        k = int(0.002 * sr); sm = np.convolve(hf, np.ones(k) / k, 'same') / vv
        for a, b, p in seg:
            if p in STOPS and b - a >= 0.04:
                def prof(t0):
                    idx = (int(t0 * sr) + (np.arange(-40, 61) * sr / 1000.0).astype(int)).clip(0, len(sm) - 1)
                    return np.maximum(-70.0, 10 * np.log10(sm[idx] + 1e-12))
                P.append(dict(p=p, fit=f.split('_')[2] in bench.FIT_SONGS, file=f, idx=i, a=a, b=b, on=prof(a), off=prof(b)))
    return P


def edge(tags, women=False):
    phrases = bench.FULL_W if women else bench.FULL
    T = {t: edge_profiles(t, phrases) for t in tags}; T['man'] = edge_profiles(tags[0], phrases, 'man')
    ms = np.arange(-40, 61); pick = [-20, -10, -5, -2, 0, 2, 4, 6, 8, 10, 15, 20, 30]
    for side in ('on', 'off'):
        print('\n3-8 kHz, dB re vowels, median per stop, ms from the label %s:  %s' % ('ONSET (closing)' if side == 'on' else 'END (release)', ' '.join('%5d' % m for m in pick)))
        for p in STOPS:
            for t in ['man'] + list(tags):
                M = np.array([r[side] for r in T[t] if r['p'] == p])
                med = np.median(M, 0)
                print('  %s %-12s n %2d  %s' % (p, t, len(M), ' '.join('%5.0f' % med[np.nonzero(ms == m)[0][0]] for m in pick)))
    json.dump({t: [dict(r, on=r['on'].round(1).tolist(), off=r['off'].round(1).tolist()) for r in v] for t, v in T.items()},
              open(os.path.join(OUT, 'edge_%s.json' % '_'.join(tags)), 'w'))


def click(tags, women=False):
    """a transient at the contact, per token (not on the median profile: the labels' own jitter smears a 2 ms event in the
    men's median and not in ours): the highest 3-8 kHz level (2 ms) within +-12 ms of the label onset, re the token's
    median level 30-15 ms before it; and the level 10 and 5 ms before the onset re the same."""
    phrases = bench.FULL_W if women else bench.FULL
    T = {t: edge_profiles(t, phrases) for t in tags}; T['man'] = edge_profiles(tags[0], phrases, 'man')
    ms = np.arange(-40, 61); pre = (ms >= -30) & (ms <= -15); win = (ms >= -12) & (ms <= 12)
    print('per stop, median over tokens: peak within +-12 ms of the onset re the level before (dB) | its time (ms) | level at -10 / -5 / +5 ms re before | level before, dB re vowels')
    for p in STOPS + ('bdg', 'ptk'):
        for t in ['man'] + list(tags):
            R = [r for r in T[t] if r['p'] in p]
            b = np.array([np.median(r['on'][pre]) for r in R]); pk = np.array([r['on'][win].max() for r in R]) - b
            tp = np.array([ms[win][int(np.argmax(r['on'][win]))] for r in R])
            at = lambda m: np.median([r['on'][ms == m][0] for r in R] - b)
            print('  %-3s %-12s n %2d  peak %+5.1f (tokens > +6: %2d)  at %+4.0f ms | %+5.1f %+5.1f %+5.1f | %5.1f' % (p, t, len(R), np.median(pk), int((pk > 6).sum()), np.median(tp), at(-10), at(-5), at(5), np.median(b)))


def tokens(a, b):
    import stop_edges as SE
    A, B = SE.run(a, 'full'), SE.run(b, 'full')
    assert len(A) == len(B)
    print('%s -> %s, per stop: the change of |ours - man| per column (closing, hold, release, hold level), tokens better / worse by > 3 dB' % (a, b))
    for p in STOPS:
        ia = [k for k, r in enumerate(A) if r['p'] == p]
        ea = np.array([np.abs(np.array(A[k]['ours']) - np.array(A[k]['man'])) for k in ia]); eb = np.array([np.abs(np.array(B[k]['ours']) - np.array(B[k]['man'])) for k in ia])
        d = eb - ea
        print('  %s n %2d  mean change %s   better / worse %s' % (p, len(ia), ' '.join('%+5.1f' % v for v in d.mean(0)),
              ' '.join('%2d/%-2d' % (int((d[:, c] < -3).sum()), int((d[:, c] > 3).sum())) for c in range(4))))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'render':
        patch(); print(HB.render(sys.argv[2], int(sys.argv[3]), sys.argv[4]))
    elif cmd == 'run':
        songs = sys.argv[sys.argv.index('--songs') + 1].split(',') if '--songs' in sys.argv else None
        run(sys.argv[2], '--women' in sys.argv, songs)
    elif cmd == 'lag':
        lag()
    elif cmd == 'plan':
        patch(); plan('--women' in sys.argv)
    elif cmd == 'edge':
        edge([a for a in sys.argv[2:] if not a.startswith('--')], '--women' in sys.argv)
    elif cmd == 'click':
        click([a for a in sys.argv[2:] if not a.startswith('--')], '--women' in sys.argv)
    elif cmd == 'tokens':
        tokens(sys.argv[2], sys.argv[3])
