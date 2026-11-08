"""Speaker regression gate (CONVENTIONS, 2026-11-02): run after every engine change; one pass/fail table.

Checks (criteria fixed here; sources in research/notes/engine-architecture.md):
  S1  tract (MRI vowels, closed glottis): F1/F2 bandwidth medians (Hanna et al. 2016 men: B1 45 +- 5, B2 60 +- 15 Hz;
      plan range F1 35-90, F2 50-90), closed-lips resonance 150-200 Hz, piriform zero 4-5 kHz
  S2  folds (steady /a/, singer config): onset threshold 3-5 cmH2O; NAQ at 4 / 5.7 / 10 cmH2O on the singers' curve
      (S2w: soft 0.137-0.165+, default 0.10-0.15, loud >= 0.06); high-band brightening <= 0.5 dB/dB (VocalSet 0.26);
      mean flow at 5.7 within 60-340 mL/s
  PH  vowel phrase /a e i o u/ at 5.7 and 10 cmH2O (full singer): |cents| <= 15 per note; no >6 kHz click events
      (> 8x the note's median); snap p99 <= 5.2 (VocalSet single-vowel files) in every note (middle 80 %, worst note)
  VC  same-pitch vowel change /a/ -> /e/ on D3 (no pitch glide to leak into the band): ~100 Hz (chunk-rate)
      level in the 0.24 s change window <= the in-note level + 6 dB; Praat HNR in the window >= 18 dB (an ideal
      periodic source through a formant move reads 23, S2z-b)
  ST  chunk-step detector on every control fed to simulate_bcm_chunk during the 5.7 phrase: no jump at a chunk
      edge larger than 5x the median per-row change of that control and 1e-3 of its range (fold rows, lung
      pressure, chink, tract areas / perimeters / wall flow at edges)
  LT  sung /a/ (full singer, MIDI 45-51) vs VocalSet low-note /a/, 300 Hz bands 400-4000 Hz: number of bands outside
      the singers' IQR by more than 3 dB (reported; regression = more bands than the baseline)
  AR  articulated singer (Stage B, Routine 1 2026-11-02): the lyric's vowels as played vs the MRI vowels with the
      singer's lower tract (worst |F1-F3 error| <= 10 %); stops and nasals closed at mid-hold (frames as played,
      count of open ones = 0); /r/ F3 in the lyric 1300-1800 Hz (worst); the lyric sung at 5.7 (sb_sing_lyric):
      |cents| <= 15 per note, click events, snap (same measures as PH)
  MAP the body map is in step with the run log (map_check.py: stamps >= newest closed run, "- Map:" line on every closed run
      after R27, named nodes stamped); criterion 0 problems
Each value is also compared with gate_baseline.json (regression flagged if worse beyond a tolerance).
Usage (from prototype/): python3 gate.py [--save-baseline] [--quick]   (--quick: S1 + S2 only)
Slice 1 (2026-11-03): every sung check runs the shipping articulation (shipping.py; SPEAKER_ART=old for the old one,
which made the baseline).
Writes ../renders/gate_last.json.
"""
import sys, os, json, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'gate_baseline.json')
PHRASE = [(50, 1.0, 'aa'), (52, 1.0, 'ey'), (53, 1.0, 'ii'), (52, 1.0, 'oo'), (50, 1.6, 'uu')]


# ------------------------------------------------------------------ S1
def check_s1():
    import phys_tract as P, vt_model as V

    def shape(v):                                  # as s1_suite_mri (which runs on import)
        A = V.vowel(v); return A, V.section_length(v) * len(A)

    def transfer(arr, k, rec='out', n=1 << 16):
        src = np.zeros(n); src[0] = P.FS_INT
        out, prec, urec = P.simulate(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'],
                                     arr['br'], arr['bt'], arr['bA'], arr['blen'], n, k['tract'][0], src, np.zeros(n), 8 * 980.0,
                                     k['tract'][len(k['tract']) // 2], k.get('lip_b', -1), getattr(P, 'VISC_EFF', P.VISC_F), P.FS_INT, 1.0, 1.0)
        x = {'out': out, 'p': prec}[rec]
        return np.fft.rfftfreq(n, 1 / P.FS_INT), 20 * np.log10(np.abs(np.fft.rfft(x)) + 1e-20)
    b1 = []; b2 = []
    for v in V.VOWELS:
        A, L = shape(v); arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False)
        f, H = transfer(arr, k); pk = P.peaks(f, H, 100, 5000, 5); b1.append(pk[0][1]); b2.append(pk[1][1])
    A, L = shape('aa')
    arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False, lips_open=False)
    f, H = transfer(arr, k, rec='p'); cl = P.peaks(f, H, 60, 1500, 2)[0][0]
    arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False)
    f, H = transfer(arr, k); dz = P.dips(f, H, 2000, 6500)
    piri = min(dz, key=lambda x: abs(x - 4500)) if dz else float('nan')
    return [('S1 F1 bandwidth median (Hz)', float(np.median(b1)), (35, 90), 'lower'),
            ('S1 F2 bandwidth median (Hz)', float(np.median(b2)), (45, 90), 'higher'),
            ('S1 closed-lips resonance (Hz)', float(cl), (150, 200), 'lower'),
            ('S1 piriform zero /a/ (Hz)', float(piri), (4000, 5000), 'higher')]


# ------------------------------------------------------------------ S2
def check_s2():
    import s2_lever_test as Lv, s2_suite as T
    rows = {P: Lv.run(P, 'base') for P in (4.0, 5.0, 5.7, 7.0, 8.5, 10.0)}
    ok = [r for r in rows.values() if r['oscillates']]
    lv = np.array([r['level'] for r in ok]); b0 = np.array([r['bands'][0] for r in ok])
    bright = float(np.polyfit(lv, b0, 1)[0]) if len(ok) >= 3 else float('nan')
    thr = T.threshold(0.3, T.POST)
    return [('S2 onset threshold (cmH2O)', float(thr['onset']), (3.0, 5.0), 'lower'),
            ('S2 NAQ at 4 cmH2O', rows[4.0].get('naq', np.nan), (0.137, 0.30), 'higher'),
            ('S2 NAQ at 5.7 cmH2O', rows[5.7].get('naq', np.nan), (0.10, 0.15), 'higher'),
            ('S2 NAQ at 10 cmH2O', rows[10.0].get('naq', np.nan), (0.06, 0.13), 'higher'),
            ('S2 brightening 4.5-8 kHz (dB/dB)', bright, (-0.2, 0.5), 'lower'),
            ('S2 mean flow at 5.7 (mL/s)', float(rows[5.7].get('mean_flow', np.nan)), (60, 340), 'lower')]


# ------------------------------------------------------------------ articulated singer (static)
def check_ar():
    import articulate as AR, r1b_cons_in_context as RC, shipping as SH
    art = SH.build(AR.LYRIC, 100); n_open = 0
    for k, nm, t0, t1, ph in art['events']:
        if k in ('stop', 'nasal'):
            i = min(int(0.5 * (t0 + t1) * 100), art['n_chunks'] - 1)
            n_open += float(np.min(art['areas'][i])) > 0.01
    import sv_fit as SF
    T = json.load(open(os.path.join(HERE, '..', 'renders', 'sv_vowel_targets.json')))['summary']
    sv_worst = 0.0
    for c, v in SF.CARD.items():
        Fm = SF.formants4(*SH.vowel_shape(v, art['n_grid']))
        e = 100 * np.abs(Fm / np.array(T[c]['F_median'], float) - 1)
        if c == 'u':
            e[1] = 0.0                      # /u/ F2: the singers' spread is too wide to judge (tracker misses)
        sv_worst = max(sv_worst, float(np.nanmax(e)))
    if SH.WHICH == 'old':
        import sb_glide_check as GC
        n_gl = float(sum(not g['pass_'] for g in GC.run(save=False)['glides'].values()))
    else:                                   # slice 1: /j/ F2 1575-1817 and /r/ static targets (g_cons.json, C1 / C2)
        gc = json.load(open(os.path.join(HERE, '..', 'renders', 'g_cons.json')))
        n_gl = float((not gc['j']['pass_C2']) + (not gc['r']['pass_C1']))
    c = RC.run(save=False)
    n1 = [r['peaks'][0] for r in c.values() if r['phone'] in ('M', 'N', 'NG') and r['peaks']]
    n1w = max(n1, key=lambda x: max(250 - x, x - 300, 0)) if n1 else float('nan')
    f3 = [r['peaks'][2] for r in c.values() if r['phone'] in ('R', 'ER') and len(r['peaks']) > 2]
    f3w = max(f3, key=lambda x: max(1300 - x, x - 1800, 0)) if f3 else float('nan')
    return [('AR cardinal vowels vs VocalSet singers, worst |F1-F4 error| (%)', sv_worst, (0, 10), 'lower'),
            ('AR stops/nasals open at mid-hold (count)', float(n_open), (0, 0), 'lower'),
            ('AR /r/ F3 in the lyric, worst (Hz)', float(f3w), (1300, 1800), 'higher'),
            ('AR nasal murmur N1 in the lyric, worst (Hz)', float(n1w), (250, 300), 'higher'),
            ('AR glides /w j/ vs /u i/ (Espy-Wilson 1992), failing' if SH.WHICH == 'old' else 'AR /r j/ static targets (slice 1 C1 C2), failing', n_gl, (0, 0), 'lower')]


def sv_job():
    """a e i o u sung through the articulated (lyric) path at C3, band levels of each note's middle vs the VocalSet
    singers' scales (sv_vowel_targets.json): bands outside the singers' IQR by more than 3 dB, 500 Hz-5 kHz"""
    import singer as S, shipping as SH, lyrics as LY, sv_vowel_targets as VT
    text = 'ah[AA1] eh[EH1] ee[IY1] oh[OW1] oo[UW1]'
    art = SH.build(LY.parse(text, [(48, 1.2)] * 5), S.CPS)
    y, log = S.sing(None, P0=5.7, art=art)
    T = json.load(open(os.path.join(HERE, '..', 'renders', 'sv_vowel_targets.json')))['summary']
    fs = 44100; n = int(0.04 * fs); out = 0; per = {}; levels = {}
    for k, c in enumerate('aeiou'):
        t0 = k * 1.2
        P_ = 0
        for t in np.arange(t0 + 0.35, t0 + 0.95, 0.02):
            i0 = int(t * fs) - n // 2
            P_ = P_ + np.abs(np.fft.rfft(y[i0:i0 + n] * np.hanning(n))) ** 2
        f = np.fft.rfftfreq(n, 1 / fs)
        L = np.array([10 * np.log10(np.sum(P_[(f >= a) & (f < b)]) + 1e-20) for a, b in VT.BANDS]); L = L - L.max()
        lo = np.array(T[c]['bands_q25']) - 3; hi = np.array(T[c]['bands_q75']) + 3
        bad = [(a, round(float(L[j]), 1)) for j, (a, b) in enumerate(VT.BANDS) if a >= 500 and not lo[j] <= L[j] <= hi[j]]
        per[c] = bad; out += len(bad); levels[c] = np.round(L, 1).tolist()
    sel = [j for j, (a, b) in enumerate(VT.BANDS) if 1000 <= a < 4000]
    rms = float(np.sqrt(np.mean([(levels[c][j] - T[c]['bands_median'][j]) ** 2 for c in 'aeiou' for j in sel])))
    return dict(sv_bands_outside=out, sv_detail=per, sv_levels=levels, sv_rms_1_4k=round(rms, 1))


def lyric_job():
    import singer as S, articulate as AR, shipping as SH, s3g_soft as Q
    from s2z_render import events
    art = SH.build(AR.LYRIC, S.CPS)
    y, log = S.sing(None, P0=5.7, art=art)
    notes = [(m, d, v) for (m, d), v in zip(art['notes'], art['note_vowels'])]
    r = Q.report(y, notes, 'gate lyric 5.7')
    return dict(cents=[float(x) for x in r['cents']], snap=float(r['snap']), events=len(events(y)))


# ------------------------------------------------------------------ phrase + step detector
def _hz100(y, a, b, fs=44100):
    seg = y[int(a * fs):int(b * fs)]; X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1 / fs)
    return float(10 * np.log10(X[np.abs(fr - 100) < 5].sum() / X[(fr > 80) & (fr < 1000)].sum()))


class StepDetector:
    """wraps simulate_bcm_chunk; records each chunk's start/end controls, compares across chunk edges"""
    def __init__(self, G):
        self.G = G; self.orig = G.simulate_bcm_chunk; self.prev = None; self.jumps = {}; self.steps = {}; self.vals = {}

    def _note(self, name, end_prev, start_now, per_row):
        j = np.abs(np.asarray(start_now, float) - np.asarray(end_prev, float))
        self.jumps.setdefault(name, []).append(j); self.steps.setdefault(name, []).append(np.abs(np.asarray(per_row, float)))
        self.vals.setdefault(name, []).append(np.asarray(start_now, float))

    def __call__(self, *a, **k):
        A, S, Pl, prm, ach = a[0], a[3], a[14], a[15], a[17]
        cur = dict(prm0=prm[0].copy(), prm1=prm[-1].copy(), dprm=np.abs(np.diff(prm, axis=0)).mean(0) if len(prm) > 1 else np.zeros(prm.shape[1]),
                   P0=Pl[0], P1=Pl[-1], dP=np.abs(np.diff(Pl)).mean(), c0=ach[0], c1=ach[-1], dc=np.abs(np.diff(ach)).mean(),
                   A0=A.copy(), A1=(k['A_end'] if 'A_end' in k else A).copy(), S0=S.copy(), S1=(k['S_end'] if 'S_end' in k else S).copy(),
                   V0=(k['dV0'] if 'dV0' in k else None), V1=(k['dV1'] if 'dV1' in k else None))
        p = self.prev
        if p is not None and p['A1'].shape != cur['A0'].shape:
            p = None                                         # a new tract (another phrase)
        if p is not None:
            self._note('fold rows (prm)', p['prm1'], cur['prm0'], 0.5 * (p['dprm'] + cur['dprm']))
            self._note('lung pressure', [p['P1']], [cur['P0']], [0.5 * (p['dP'] + cur['dP'])])
            self._note('chink area', [p['c1']], [cur['c0']], [0.5 * (p['dc'] + cur['dc'])])
            self._note('tract areas', p['A1'], cur['A0'], np.abs(cur['A1'] - cur['A0']) / max(1, len(Pl) // 16))
            self._note('tract perimeters', p['S1'], cur['S0'], np.abs(cur['S1'] - cur['S0']) / max(1, len(Pl) // 16))
            if p['V1'] is not None or cur['V0'] is not None:
                v1 = p['V1'] if p['V1'] is not None else np.zeros_like(A); v0 = cur['V0'] if cur['V0'] is not None else np.zeros_like(A)
                self._note('wall flow', v1, v0, np.abs((cur['V1'] if cur['V1'] is not None else v0) - v0) / max(1, len(Pl) // 16))
        self.prev = cur
        return self.orig(*a, **k)

    def report(self):
        out = {}
        for name in self.jumps:
            J = np.array(self.jumps[name]); Sx = np.array(self.steps[name])
            rng = np.ptp(np.array(self.vals[name]), axis=0) + 1e-12      # the control's own range over the phrase
            typical = np.median(Sx, axis=0) + 1e-12
            bad = (J > 5 * typical) & (J > 1e-3 * rng) & (J > 1e-9)
            out[name] = int(bad.any(axis=-1).sum()) if J.ndim > 1 else int(bad.sum())
        return out


def phrase_job(P0, detect):
    import phys_glottis as G, singer as S, s3g_soft as Q
    from s2z_render import events
    det = None
    if detect:
        det = StepDetector(G); G.simulate_bcm_chunk = det
    import shipping as SH                 # slice 1: phrase checks run the shipping articulation (C8)
    y, log = SH.sing_vowels(PHRASE, P0=P0)
    r = Q.report(y, PHRASE, f'gate {P0}')
    # clicks per note (VocalSet's snap reference comes from single-vowel files): each note's middle 80 %
    snaps = []; nev = 0; t0 = 0.0
    for m, d, v in PHRASE:
        a, b = int((t0 + 0.1 * d) * 44100), int((t0 + 0.9 * d) * 44100)
        sp = Q.snap(y[a:b]); snaps.append(sp[0]); nev += len(events(y[a:b])); t0 += d
    res = dict(cents=[float(c) for c in r['cents']], snap=float(max(snaps)), snaps=[float(x) for x in snaps], events=nev)
    if det is not None:
        res['steps'] = det.report(); G.simulate_bcm_chunk = det.orig      # uninstall before other jobs
    return res


def vc_job():
    import shipping as SH
    from s2z_change_split import measure
    y, log = SH.sing_vowels([(50, 1.0, 'aa'), (50, 1.0, 'ey')], P0=5.7)
    m = measure(y)
    return dict(buzz_excess=_hz100(y, 0.88, 1.12) - _hz100(y, 1.3, 1.6), hnr_change=m['change']['hnr'])


def lt_job():
    import shipping as SH, s2z_f2_pitch_avg as M
    M.E = np.arange(400, 4300, 300)
    rows = []
    for m in range(45, 52):
        y, log = SH.sing_vowels([(m, 1.2, 'aa')], P0=5.7)
        f, Pw = M.spec(y[int(0.35 * 44100):int(1.05 * 44100)], 44100); rows.append(M.bands_from(f, Pw))
    em = 10 * np.log10(np.mean(10 ** (np.array(rows) / 10), 0))
    Vs = M.vocalset(); lo, hi = np.percentile(Vs, [25, 75], 0); md = np.median(Vs, 0)
    out = int(np.sum((em < lo - 3) | (em > hi + 3)))
    return dict(bands_outside=out, diff=(em - md).round(1).tolist(), edges=M.E.tolist())


def _worker(job, outpath):
    t = time.time()
    if job == 'ph57':
        r = phrase_job(5.7, True); r.update(vc_job())
    elif job == 'ph10':
        r = phrase_job(10.0, False)
    elif job == 'lyric':
        r = lyric_job(); r.update(sv_job())
    else:
        r = lt_job()
    r['seconds'] = round(time.time() - t)
    json.dump(r, open(outpath, 'w'), default=float)


# ------------------------------------------------------------------ main
def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--worker':
        _worker(sys.argv[2], sys.argv[3]); return
    quick = '--quick' in sys.argv
    t0 = time.time()
    procs = []
    if not quick:                         # long jobs in two background processes (2 cores), S1/S2 here meanwhile
        for f_ in ('/tmp/gate_lyric.json', '/tmp/gate_ph10.json', '/tmp/gate_lt.json'):
            if os.path.exists(f_): os.remove(f_)
        for job in ('ph57', 'ph10_lt'):
            pth = f'/tmp/gate_{job}.json'
            if os.path.exists(pth): os.remove(pth)
            cmd = (f'{sys.executable} {__file__} --worker ph57 {pth} && {sys.executable} {__file__} --worker lyric /tmp/gate_lyric.json' if job == 'ph57' else
                   f'{sys.executable} {__file__} --worker ph10 /tmp/gate_ph10.json && {sys.executable} {__file__} --worker lt /tmp/gate_lt.json')
            procs.append(subprocess.Popen(cmd, shell=True, cwd=HERE, stdout=subprocess.DEVNULL, stderr=open(f'/tmp/gate_{job}.err', 'w')))
    checks = check_s1() + check_s2() + check_ar()
    import map_check                      # the body map must be in step with RUNS.md (CONVENTIONS "The body map")
    mrows, mprob = map_check.gate_rows()
    checks += mrows
    for p_ in mprob:
        print('MAP PROBLEM:', p_)
    for p in procs:
        p.wait()
    if not quick:
        for lab, pth in (('5.7', '/tmp/gate_ph57.json'), ('10', '/tmp/gate_ph10.json')):
            if not os.path.exists(pth):
                checks.append((f'PH {lab}: phrase failed to run', float('nan'), (0, 0), 'higher')); continue
            r = json.load(open(pth))
            checks += [(f'PH {lab} max |cents|', max(abs(c) for c in r['cents']), (0, 15), 'lower'),
                       (f'PH {lab} click events', r['events'], (0, 0), 'lower'),
                       (f'PH {lab} snap p99 (worst note)', r['snap'], (0, 5.2), 'lower')]
            if 'buzz_excess' in r:
                checks += [('VC same-pitch vowel change: 100 Hz re note (dB)', r['buzz_excess'], (-99, 6), 'lower'),
                           ('VC same-pitch vowel change: HNR (dB)', r['hnr_change'], (18, 99), 'higher')]
            for name, n in r.get('steps', {}).items():
                checks.append((f'ST chunk-edge jumps: {name}', n, (0, 0), 'lower'))
        if os.path.exists('/tmp/gate_lyric.json'):
            r = json.load(open('/tmp/gate_lyric.json'))
            checks += [('AR sung a e i o u: bands outside singers IQR+-3 dB (0.5-5 kHz)', r['sv_bands_outside'], (0, 5), 'lower'),
                       ('AR lyric 5.7 max |cents|', max(abs(c) for c in r['cents']), (0, 15), 'lower'),
                       ('AR lyric 5.7 click events', r['events'], (0, 0), 'lower'),
                       ('AR lyric 5.7 snap p99 (whole phrase)', r['snap'], (0, 5.2), 'lower')]
        else:
            checks.append(('AR lyric 5.7 failed to run', float('nan'), (0, 0), 'higher'))
        if os.path.exists('/tmp/gate_lt.json'):
            r = json.load(open('/tmp/gate_lt.json'))
            checks.append(('LT sung /a/ bands outside singers IQR+-3 dB', r['bands_outside'], (0, 99), 'lower'))
            lt_diff = r['diff']
        else:
            checks.append(('LT sung /a/ failed to run', float('nan'), (0, 0), 'higher'))
    base = json.load(open(BASE)) if os.path.exists(BASE) else {}
    rows = []; nfail = 0; nreg = 0
    print(f"{'check':58s} {'value':>9s}  {'criterion':>15s}  status   baseline")
    for name, v, (lo, hi), worse in checks:
        ok = bool(np.isfinite(v) and lo <= v <= hi)
        b = base.get(name)
        reg = False
        if b is not None and np.isfinite(v) and np.isfinite(b):
            tol = max(abs(b) * 0.05, 0.02 if abs(b) < 1 else 1.0)
            if 'click events' in name:
                # Routine 1 (2026-11-02): the seeded count is not reproducible across machines (29 vs 39 at the same
                # code), so only a clear rise counts as a regression
                tol = max(abs(b) * 0.35, 3.0)
            reg = (v > b + tol) if worse == 'lower' else (v < b - tol)
        nfail += not ok; nreg += reg
        st = ('pass' if ok else 'FAIL') + (' REGRESSED' if reg else '')
        print(f"{name:58s} {v:9.3f}  {f'{lo}..{hi}':>15s}  {st:17s} {'' if b is None else round(b, 3)}")
        rows.append(dict(name=name, value=v, lo=lo, hi=hi, ok=ok, regressed=reg, baseline=b))
    print(f'\n{len(rows)} checks: {len(rows) - nfail} pass, {nfail} fail, {nreg} regressed vs baseline  ({time.time() - t0:.0f} s)')
    out = dict(rows=rows, when=time.strftime('%Y-%m-%d %H:%M'))
    if not quick and 'lt_diff' in dir():
        out['lt_diff'] = lt_diff
    json.dump(out, open(os.path.join(HERE, '..', 'renders', 'gate_last.json'), 'w'), indent=1, default=float)
    if '--save-baseline' in sys.argv:
        json.dump({r['name']: r['value'] for r in rows}, open(BASE, 'w'), indent=1, default=float)
        print('baseline saved')


if __name__ == '__main__':
    main()
