"""S7 probe (plan revision 7, 2026-11-12): why the woman's renders diverge while her folds are held open.

A held vowel with an h in its middle (0.4-0.7 s, the folds abducted), by body, lung pressure and variant. The variants are
made in memory from v2.py's own text (nothing in the body changes):
    old     v2 as it is: the breath noise's Reynolds number from the glottal flow of the same sample
    smooth  the Reynolds number from the glottal flow low-passed at 500 Hz (the jet speed's own smoothing, Birkholz 2014)
V2_ASP in the environment sets the breath noise's level as usual (body.json: 9; 1 = the published level).

    V2_BODY=female python3 s7_probe.py held [old|smooth] [vowels aa,ae,ii] [cmH2O 5.7,8,10,12.5,15]
        per row: first divergence (s) or the h's bands (0.1-0.5 / 0.5-2 / 2-5 / 5-12 kHz, dB), the h's glottal flow
        (median, sd, cm3/s)
    V2_BODY=female python3 s7_probe.py gate
        revision 7's finiteness check for gate.py: her held aa + h at 12.5 cmH2O on v2 as it is
    V2_BODY=female python3 s7_probe.py trace [cmH2O 10]
        the state of the last samples before the divergence on aa: glottal flow, fold positions, pressures below / above

Record: research/runs/s7/note.md (held.txt, trace.txt). The 64-phrase rows of the note were bench.py runs on a scratch
copy of the prototype with the `smooth` variant as v2.py.
"""
import os, sys, types
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def v2_variant(smooth, debug=False, branch=False):
    """v2 compiled as its own module with revision 7's switches set (old: V2_ASPLP / V2_BRANCH 0 = v2 before the
    repairs; smooth: the Reynolds number from the smoothed flow; branch: the branch edge from the cell's area now), the
    loud failure off (the probe studies the divergence), and for `trace` the fold state written out. Since revision 7's
    row 1 the variants are switches in v2.py; only `trace` still edits its text."""
    s = open(os.path.join(HERE, 'v2.py')).read()

    def rep(a, b):
        nonlocal s
        assert a in s, 'v2.py changed: ' + a
        s = s.replace(a, b)
    s = s.replace("cache=True", "cache=False")          # a module made from text has no file to cache beside
    rep("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = %r" % HERE)
    env = dict(V2_ASPLP='1' if smooth else '0', V2_BRANCH='1' if branch else '0', V2_NONFINITE_OK='1')
    old = {k: os.environ.get(k) for k in env}; os.environ.update(env)
    if debug:
        rep("out = np.zeros(N); ug_o = np.zeros(N); a1_o = np.zeros(N)", "out = np.zeros(N); ug_o = np.zeros(N); a1_o = np.zeros((N, 4))")
        rep("        out[n] = o_; ug_o[n] = ug; a1_o[n] = Amin\n",
            "        out[n] = o_; ug_o[n] = ug; a1_o[n, 0] = x1; a1_o[n, 1] = x2; a1_o[n, 2] = Ps; a1_o[n, 3] = Pt\n")
    m = types.ModuleType('v2_s7'); m.__file__ = os.path.join(HERE, 'v2.py')
    try:
        exec(compile(s, 'v2_s7', 'exec'), m.__dict__)
    finally:
        for k, v in old.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
    return m


def gate_check():
    """revision 7 (d), for gate.py: the woman's held aa with an h at 12.5 cmH2O on v2 as it is (V2_ASP from body.json)
    stays finite (before the repairs it diverged at 0.434 s, held.txt). -> (finite, text)"""
    import v2
    try:
        y, ug, ag = held(v2, 'aa', 12.5, 1.9)
    except v2.NonFinite as e:
        return False, 'her held aa + h at 12.5 cmH2O: non-finite at %.3f s' % e.t
    return True, 'her held aa + h at 12.5 cmH2O finite (flow sd in the h %.0f cm3/s)' % ug[int(0.47 * v2.FS):int(0.67 * v2.FS)].std()


def held(v2, v, P0, q, dur=0.9):
    import score as SC
    x = SC.targets()[v]; A, L = SC.frame_areas(x, 47); nf = int(dur * v2.CPS); N = int(nf / v2.CPS * v2.FS)
    ad = np.ones(nf); t = np.arange(nf) / v2.CPS; ad[(t > 0.4) & (t < 0.7)] = v2.H_ADD      # the plan's h: fully abducted
    k = 3; ad = np.convolve(np.r_[np.ones(k), ad, np.ones(k)], np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]
    return v2.synth(np.repeat(A[None], nf, 0), np.full(nf, L), np.zeros(nf), ad, np.full(nf, q * v2.F0_Q1), v2.lung(N, P0, release=0.1))


if __name__ == '__main__':
    import cfg  # noqa: F401
    cmd = sys.argv[1]; body = os.environ.get('V2_BODY', 'male'); q = 1.9 if body == 'female' else 1.2      # ~ each body's reference note
    if cmd == 'held':
        from scipy.signal import welch
        var = sys.argv[2] if len(sys.argv) > 2 else 'old'
        vs = (sys.argv[3] if len(sys.argv) > 3 else 'aa,ae,ii').split(',')
        Ps = [float(p) for p in (sys.argv[4] if len(sys.argv) > 4 else '5.7,8,10,12.5,15').split(',')]
        v2 = v2_variant(var == 'smooth')
        print('%s, V2_ASP %g, %s' % (body, v2.ASPG, var))
        for v in vs:
            for P0 in Ps:
                y, ug, ag = held(v2, v, P0, q)
                bad = np.nonzero(~np.isfinite(ug) | (np.abs(ug) > 1e5))[0]
                if len(bad):
                    print('%-3s %4.1f  diverges at %.3f s' % (v, P0, bad[0] / v2.FS)); continue
                f, p = welch(y[int(0.47 * 44100):int(0.67 * 44100)], 44100, nperseg=2048)
                b = ' '.join('%6.1f' % (10 * np.log10(p[(f >= lo) & (f < hi)].sum() + 1e-30)) for lo, hi in ((100, 500), (500, 2000), (2000, 5000), (5000, 12000)))
                u = ug[int(0.47 * v2.FS):int(0.67 * v2.FS)]
                print('%-3s %4.1f  h bands %s   flow %4.0f sd %3.0f' % (v, P0, b, np.median(u), u.std()), flush=True)
    elif cmd == 'gate':           # V2_BODY=female python3 s7_probe.py gate  (gate.py runs it)
        ok, txt = gate_check(); print(txt); sys.exit(0 if ok else 1)
    elif cmd == 'trace':
        P0 = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
        v2 = v2_variant(False, debug=True)
        y, ug, d = held(v2, 'aa', P0, q)
        bad = np.nonzero(~np.isfinite(d[:, 0]) | (np.abs(d[:, 0]) > 1))[0]
        if not len(bad):
            print('no divergence'); sys.exit()
        b = bad[0]; print('%s aa %.1f cmH2O: fold position > 1 cm at %.4f s. Samples before it:' % (body, P0, b / v2.FS))
        print('   n   flow cm3/s   x1 cm     x2 cm     below      above (dyn/cm2)')
        for n in list(range(b - 4000, b - 80, 800)) + list(range(b - 80, b - 30, 5)) + list(range(b - 30, b + 1, 3)):
            print('%5d %10.4g %9.4g %9.4g %10.4g %10.4g' % (n - b, ug[n], d[n, 0], d[n, 1], d[n, 2], d[n, 3]))
