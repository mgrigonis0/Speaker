"""The gate of the live body (stage 0, 2026-11-10; the old engine's gate is archive/gate.py, last run at R28).

    python3 gate.py            run every check, exit 1 on a failure
    python3 gate.py record     store today's plan hashes and the moon line's sound print as the reference
                               (only after a change that is MEANT to change the plan or the sound, in the same commit)

Checks (each on a known case; about a minute):
  map      map_check.py: the records are in step with the runs
  tube     uniform 17.5 cm rigid tube: resonances = c / 4L odd multiples with the piston end correction (R36 check 1)
  losses   closed-glottis bandwidths of the moon line's most open frame stay where R37 measured them
  vowel    the held vowel voices, and its pitch at Q = 1 is the calibrated one (R40: 160.9 Hz; set I: 163.9; d35 zipper closure: 176.4)
  plan     the three test lines' movement plans are the recorded ones (hash)
  sound    the moon line renders with no NaN, twice the same, and its sound print matches the recorded one
  finite   the woman's held aa with an h at 12.5 cmH2O stays finite (plan revision 7: it diverged before the repairs;
           s7_probe.py gate, in its own process with V2_BODY=female)
The scoreboard against the men is bench.py (a fast run after every change to the body); this gate only says that
nothing broke.
"""
import cfg
import os, sys, json, hashlib, subprocess, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, 'gate_ref.json')
TUBE = (477.0, 1432.0, 2387.0, 3342.0)          # Hz, c / 4L with the 0.85 r end correction (R36)
F0_Q1 = 176.4                                   # Hz, held /u/ at Q = 1 with the triangular glottis (R40: 160.9; set I
                                                # defaults 2026-11-19, folds resting closed V2_AADD=0: 163.9; d35 V2_ZIP 0.03: 176.4)
BANDS = ((100, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000))


def plan_hash(line):
    import v2
    art, areas, lens, vp, addu, f0, cps = v2.plan(line)
    h = hashlib.sha1()
    for a in (areas, lens, vp, addu, f0, np.asarray(art['teeth'], float)):
        h.update(np.ascontiguousarray(np.round(np.asarray(a, float), 9)).tobytes())
    h.update(json.dumps([list(map(str, e)) for e in art['events']]).encode())
    return h.hexdigest()[:16]


def moon():
    import v2
    art, areas, lens, vp, addu, f0, cps = v2.plan('moon')
    N = int(len(lens) / cps * v2.FS)
    hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    y, ug, ag = v2.synth(areas, lens, vp, addu, f0, v2.lung(N, 5.7), teeth=art['teeth'], holds=hv, releases=art.get('releases'))
    return np.asarray(y, float)


def sound_print(y, sr=44100):
    """level per 50 ms in six bands, dB re the loudest frame of the whole sound (small, readable, machine-independent
    to well under 0.1 dB)"""
    from scipy.signal import stft
    f, t, Z = stft(y, sr, nperseg=2048, noverlap=1024)
    P = np.abs(Z) ** 2
    hop = max(1, int(round(0.05 / (t[1] - t[0]))))
    out = []
    for lo, hi in BANDS:
        e = P[(f >= lo) & (f < hi)].sum(0)
        e = e[:len(e) // hop * hop].reshape(-1, hop).mean(1)
        out.append(e)
    E = np.array(out); E = 10 * np.log10(E / E.sum(0).max() + 1e-12)
    return np.round(np.maximum(E, -90.0), 2)


def resonances(o, dt, fmax=4000.0, near=150.0):
    """main resonances of an impulse response: spectrum peaks that are the largest within +-near Hz (a lossless tube's
    response is cut off at the end of the run, so v2.peaks_bw also lists the side lobes), with -3 dB widths"""
    x = o[16:]; nf = 1 << 20
    H2 = np.abs(np.fft.rfft(x, nf)) ** 2; f = np.fft.rfftfreq(nf, dt); w = int(near / f[1])
    out = []
    i = int(150 / f[1])
    while f[i] < fmax:
        j = i + int(np.argmax(H2[i:i + w]))
        if j > i and j < i + w - 1 and H2[j] >= H2[max(0, j - w):j + w].max() and H2[j] > 1e-6 * H2[int(150 / f[1]):int(fmax / f[1])].max():
            lo = hi = j
            while lo > 0 and H2[lo] > H2[j] / 2: lo -= 1
            while hi < len(H2) - 1 and H2[hi] > H2[j] / 2: hi += 1
            out.append((round(float(f[j])), round(float(f[hi] - f[lo]), 1))); i = j + w
        else:
            i += w // 2
    return out


def checks(record=False):
    import v2
    ref = json.load(open(REF)) if os.path.exists(REF) else {}
    res = []

    def add(name, ok, text): res.append((name, bool(ok), text)); print('%-7s %s  %s' % (name, 'pass' if ok else 'FAIL', text), flush=True)

    r = subprocess.run([sys.executable, os.path.join(HERE, 'map_check.py')], capture_output=True, text=True, cwd=HERE)
    add('map', r.returncode == 0, (r.stdout.strip().splitlines() or ['(no output)'])[-1][:110])

    pk = resonances(v2.impulse(np.full(44, 3.0), 17.5, walls=False, bll=0.0, piri=False), v2.DT)[:4]
    err = max(abs(p[0] - q) / q for p, q in zip(pk, TUBE)) if len(pk) >= 3 else 1.0
    add('tube', err <= 0.01, '%s Hz, worst %.2f %% from c / 4L (limit 1 %%)' % (' / '.join(str(p[0]) for p in pk), 100 * err))

    art, areas, lens, vp, addu, f0, cps = v2.plan('moon')
    k = int(np.argmax(np.min(areas[:, 5:], 1)))
    bw = [list(map(float, p)) for p in resonances(v2.impulse(areas[k], lens[k]), v2.DT)[:3]]
    if record or 'losses' not in ref:
        ref['losses'] = bw; add('losses', True, 'recorded %s' % bw)
    else:
        d = max(max(abs(a[0] - b[0]) / b[0], abs(a[1] - b[1]) / max(b[1], 1.0)) for a, b in zip(bw, ref['losses'])) if bw and len(bw) == len(ref['losses']) else 1.0
        add('losses', d <= 0.02, 'F / B %s (recorded %s; limit 2 %%)' % (bw, ref['losses']))

    kf = int(1.2 * cps); nf = 60
    A = np.repeat(areas[kf:kf + 1], nf, 0); N = int(nf / cps * v2.FS)
    q1 = v2.F0_Q1; v2.F0_Q1 = 130.0                       # as `v2.py vowel`: the command 130 Hz at Q = 1
    try:
        y, ug, ag = v2.synth(A, np.full(nf, lens[kf]), np.zeros(nf), np.ones(nf), np.full(nf, 130.0), v2.lung(N, 5.7))
    finally:
        v2.F0_Q1 = q1
    fv = v2.f0_of(y[int(0.3 * 44100):int(0.55 * 44100)], 44100); ac = float(ug[N // 2:].max() - ug[N // 2:].min())
    f0x = 130.0 if v2.GLOTTIS == 'geo' else F0_Q1         # d36: the geometric glottis sings the command itself
    add('vowel', abs(fv - f0x) <= 2.0 and ac > 100, 'pitch at Q = 1 %.1f Hz (expected %.1f, limit 2 Hz), glottal flow swing %.0f cm3/s' % (fv, f0x, ac))

    hs = {l: plan_hash(l) for l in ('row', 'sells', 'moon')}
    if record or 'plan' not in ref:
        ref['plan'] = hs; add('plan', True, 'recorded')
    else:
        bad = [l for l in hs if hs[l] != ref['plan'].get(l)]
        add('plan', not bad, 'all three lines as recorded' if not bad else 'changed: ' + ', '.join(bad))

    try:
        y1 = moon(); y2 = moon()
    except v2.NonFinite as e:                       # revision 7 (d): v2 raises on a non-finite render
        add('sound', False, str(e)); y1 = y2 = None
    if y1 is not None:
        _sound(ref, record, add, y1, y2)
    r = subprocess.run([sys.executable, os.path.join(HERE, 's7_probe.py'), 'gate'], capture_output=True, text=True, cwd=HERE,
                       env=dict(os.environ, V2_BODY='female'))
    add('finite', r.returncode == 0, (r.stdout.strip().splitlines() or [r.stderr.strip()[-110:]])[-1][:110])
    if record or not os.path.exists(REF):
        json.dump(ref, open(REF, 'w'))
    return res


def _sound(ref, record, add, y1, y2):
    same = bool(np.array_equal(y1, y2)); fin = bool(np.all(np.isfinite(y1)))
    sp = sound_print(y1 / (np.abs(y1).max() + 1e-12))
    if record or 'sound' not in ref:
        ref['sound'] = sp.tolist(); add('sound', fin and same, 'recorded (finite %s, repeatable %s)' % (fin, same))
    else:
        R = np.array(ref['sound'])
        d = float(np.max(np.abs(sp - R)[np.maximum(sp, R) > -60])) if sp.shape == R.shape else 99.0
        add('sound', fin and same and d <= 0.5, 'finite %s, repeatable %s, sound print within %.2f dB of the recorded one (limit 0.5)' % (fin, same, d))


if __name__ == '__main__':
    t0 = time.time()
    res = checks(record=len(sys.argv) > 1 and sys.argv[1] == 'record')
    bad = [n for n, ok, _ in res if not ok]
    print('gate: %s (%.0f s)' % ('all pass' if not bad else 'FAILED: ' + ', '.join(bad), time.time() - t0))
    sys.exit(1 if bad else 0)
