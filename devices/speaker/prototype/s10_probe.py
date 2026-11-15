"""s10 probe (Fable's review of the walls batch `runs/wl`, 2026-11-13): are the walls' values those of a person's tract?

The lumped wall has a direct acoustic measurement of its own: with the lips and the glottis shut the air in the tract
springs against the walls' mass. Fant 1972 (STL-QPSR 2-3, read): that closed-tract resonance Fw is 150-200 Hz in men,
its bandwidth 75-100 Hz, and every vowel's first formant is F1^2 = F1(rigid)^2 + Fw^2. Nothing in the body changes: the
wall constants are set on the loaded module (v2.arrays reads them at call time), measurement only.

    python3 s10_probe.py closed      Fw and its bandwidth (tract sealed, the walls' own flow) + F1 / B1 of held aa ii uu,
                                     rigid and yielding, per wall set -> runs/s10/closed.json
    python3 s10_probe.py sg          what V2_WALL_M does to the subglottal walls (v2.SG_R is derived from WALL_M)
    python3 s10_probe.py voiced <tag> the voiced share of every b d g hold (>= 40 ms) of a rendered row and of the men at
                                     the same labels (Praat pitch, 2 ms steps, 70-500 Hz) and the hold's 0.1-1 kHz level
                                     by thirds of the hold, dB re the file's vowels; st4-d: the burst = the highest 3-8 kHz level (2 ms)
                                     from 60 % of the label to 15 ms after it; [--women] -> runs/s10/voiced_<tag>[_women].json
    python3 s10_probe.py holds <tag> st4b_probe's table (12 b d g holds) under the environment's V2_EXP / V2_EXPSEAL
                                     -> runs/s10/holds_<tag>.json
"""
import os, sys, json
import numpy as np
import v2, score as SC

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, '..', 'research', 'runs')
STAGE_A_K = 3.0 * (2 * np.pi * 30.0) ** 2
# name: (m g/cm^2, r dyn s/cm^3, k dyn/cm^3). 'wl' is the walls batch (runs/wl: Ishizaka's ranges' middles for m and C,
# Stage A's r kept). 'story' is the set a time-domain airway paper prints as taken from Ishizaka et al. 1975 (PMC4257962,
# table I, read 2026-11-13). Rows only, no design value.
SETS = {'stage_a': (3.0, 1375.0, STAGE_A_K), 'wl': (1.5, 1375.0, 1.0 / 2e-5), 'story': (1.5, 800.0, 66667.0)}


def set_walls(m, r, k):
    v2.WALL_M, v2.WALL_R, v2.WALL_K = m, r, k


def response(areas, L, sealed=False, walls=True, dur=0.5):
    """v2.impulse's excitation. sealed: lips at the floor and the output is the walls' own flow (R37's radiating walls),
    i.e. what the sealed tract does; else the lips' outflow as v2.impulse"""
    areas = np.asarray(areas, float).copy()
    if sealed: areas[-2:] = v2.FLOOR
    n = len(areas); net, key = v2.build(n, areas, L)
    cA, cl, cwall, cper, Mw, Bw, Kw, E, eL, eR, kf, kb, eaux, kbl, wm = v2.arrays(net)
    if not walls: cwall[:] = 0
    N = int(dur * v2.FS)
    Af = np.vstack([areas, areas]); Am = np.zeros_like(Af); Lf = np.full(2, L); Lm = np.zeros(2)
    vpf = np.full(2, v2.FLOOR); vpm = np.zeros(2)
    z = np.zeros(N); vex = np.zeros(N); vex[8:12] = -1e-3 * np.arange(1, 5) / 4.0; vex[12:] = -1e-3
    cex = np.zeros(n); cex[0] = 1.0
    o, ug, ag = v2.run(N, v2.FS / 100.0, n, Af, Am, Lf, Lm, vpf, vpm, np.full(N, -1.0), np.ones(N), z, z, z, np.full(2, 1.9),
                       0.0, 0.0, 1.0, vex, cex, cA, cl, cwall, cper, Mw, Bw, Kw, E, eL, eR, kf, kb, eaux, key['glot'], key['lip'],
                       key['nos'], False, v2.KIN, v2.FLOOR, v2.SLIT, kbl, wm, v2.BLL, bool(sealed), v2.LG * v2.FOLD_L,
                       v2.FOLD_L, 1.0, v2.ASPLP, v2.BRANCH)
    return o


def first_peak(o, lo, hi):
    """the strongest peak of the spectrum in lo..hi Hz and its -3 dB width"""
    x = np.diff(o[16:]); nf = 1 << 21
    H2 = np.abs(np.fft.rfft(x, nf)) ** 2; f = np.fft.rfftfreq(nf, v2.DT)
    m = (f >= lo) & (f <= hi); i = np.nonzero(m)[0][np.argmax(H2[m])]
    a = i
    while a > 1 and H2[a] > H2[i] / 2: a -= 1
    b = i
    while b < len(H2) - 2 and H2[b] > H2[i] / 2: b += 1
    return float(f[i]), float(f[b] - f[a])


def closed():
    T = SC.targets(); out = {}
    shapes = {v: SC.frame_areas(T[v], 47) for v in ('aa', 'ii', 'uu')}
    RNG = {'aa': (400, 800), 'ii': (200, 520), 'uu': (250, 560)}          # each vowel's F1 region
    rigid = {v: first_peak(response(A, L, walls=False), *RNG[v]) for v, (A, L) in shapes.items()}
    print('rigid walls: ' + '  '.join('%s F1 %.0f B1 %.0f' % (v, *rigid[v]) for v in rigid))
    print('people (Fant 1972): closed-tract resonance 150-200 Hz, its bandwidth 75-100 Hz (men)')
    keep = (v2.WALL_M, v2.WALL_R, v2.WALL_K)
    for name, (m, r, k) in SETS.items():
        set_walls(m, r, k); row = dict(m=m, r=r, k=k, lumped_bw=r / (2 * np.pi * m))
        for v, (A, L) in shapes.items():
            fw, bw = first_peak(response(A, L, sealed=True), 60, 600)
            f1, b1 = first_peak(response(A, L), *RNG[v])
            row[v] = dict(Fw=fw, Bw=bw, F1=f1, B1=b1, F1_rigid=rigid[v][0], B1_rigid=rigid[v][1],
                          Fw_from_F1=float(np.sqrt(max(f1 ** 2 - rigid[v][0] ** 2, 0.0))))
        out[name] = row
        print('%-8s m %.1f r %4.0f k %6.0f (r / 2 pi m = %3.0f Hz):' % (name, m, r, k, row['lumped_bw']))
        for v in shapes:
            q = row[v]
            print('   %s sealed: Fw %3.0f Hz, bandwidth %3.0f | open: F1 %3.0f (rigid %3.0f -> Fw by Fant %3.0f), B1 %2.0f (rigid %2.0f)'
                  % (v, q['Fw'], q['Bw'], q['F1'], q['F1_rigid'], q['Fw_from_F1'], q['B1'], q['B1_rigid']))
    set_walls(*keep)
    os.makedirs(os.path.join(RUNS, 's10'), exist_ok=True)
    json.dump(out, open(os.path.join(RUNS, 's10', 'closed.json'), 'w'), indent=1)


def sg():
    print('v2 as loaded: WALL_M %.2f, SG_M %.2f, SG_R %.0f (Stage A: 0.43 x 1375 / 3.0 = %.0f)' % (
        v2.WALL_M, v2.SG_M, v2.SG_R, 0.43 * 1375 / 3.0))


def holds(tag, nmax=12):
    import st4b_probe as P, bench
    pick = [(f, i) for f, i in bench.FULL if any(p in ('b', 'd', 'g') and b - a >= 0.04 for a, b, p in P.HB.phrases(f)[i][2])]
    R = []
    for f, i in pick[:nmax]: R += P.one(f, i)
    os.makedirs(os.path.join(RUNS, 's10'), exist_ok=True)
    json.dump(dict(meta=dict(exp=v2.EXPV, expt=v2.EXPT, expseal=v2.EXPSEAL), holds=R), open(os.path.join(RUNS, 's10', 'holds_%s.json' % tag), 'w'), indent=1)
    print('%s (expansion %.0f ml, tau %.0f ms, EXPSEAL %d): %d holds' % (tag, v2.EXPV, 1000 * v2.EXPT, v2.EXPSEAL, len(R)))
    for k, (u, w) in enumerate(P.WIN):
        g = [r for r in R if 'ac%d' % k in r]
        print('  %2.0f-%s ms: n %2d  AC %.2f (< 0.2: %2d)  level %+6.1f dB re the vowels' % (
            1000 * u, 'end' if w is None else '%.0f' % (1000 * w), len(g), np.median([r['ac%d' % k] for r in g]),
            sum(r['ac%d' % k] < 0.2 for r in g), np.median([r['db%d' % k] for r in g])))


def voiced(tag, women=False):
    import glob, parselmouth, bench, human_bench as HB
    from scipy.signal import butter, sosfiltfilt
    want = {'hb_%s_p%02d_%s.json' % (f, i, tag) for f, i in (bench.FULL_W if women else bench.FULL)}
    rows = []
    def meas(path, seg):
        sr, x = HB.read_wav(path); x = np.asarray(x, float)
        pt = parselmouth.Sound(x, sr).to_pitch(time_step=0.002, pitch_floor=70, pitch_ceiling=900 if women else 500)
        tp, fp = pt.xs(), pt.selected_array['frequency']
        lf = sosfiltfilt(butter(4, [100, 1000], 'band', fs=sr, output='sos'), x) ** 2
        k2 = int(0.002 * sr); hf = np.convolve(sosfiltfilt(butter(4, [3000, 8000], 'band', fs=sr, output='sos'), x) ** 2, np.ones(k2) / k2, 'same')   # st4-d: the burst
        vv = np.median([np.mean(lf[int(a * sr):int(b * sr)]) for a, b, p in seg if p in HB.VOWELS])
        out = []
        for a, b, p in seg:
            if p in ('b', 'd', 'g') and b - a >= 0.04:
                m = (tp >= a) & (tp < b); th = np.linspace(a, b, 4)
                out.append(dict(p=p, dur=b - a, share=float(np.mean(fp[m] > 0)) if m.any() else 0.0,
                                burst=float(max(-60.0, 10 * np.log10(hf[int((a + 0.6 * (b - a)) * sr):int((b + 0.015) * sr)].max() / vv + 1e-12))),
                                lev=[float(10 * np.log10(np.mean(lf[int(u * sr):int(w * sr)]) / vv + 1e-12)) for u, w in zip(th[:-1], th[1:])]))
        return out
    for j in sorted(glob.glob(os.path.join(HB.REN, 'hb_*_%s.json' % tag))):
        if os.path.basename(j) not in want: continue
        J = json.load(open(j)); fn = os.path.basename(j)[:-5]; HB.ensure_files(fn, J)
        seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        O = meas(os.path.join(HB.REN, fn + '.wav'), seg); M = meas(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (J['name'], J['idx'])), seg)
        song = J['name'].split('_')[-1]
        for o, m in zip(O, M): rows.append(dict(p=o['p'], fit=song in bench.FIT_SONGS, dur=o['dur'], ours=o, man=m))
    json.dump(rows, open(os.path.join(RUNS, 's10', 'voiced_%s%s.json' % (tag, '_women' if women else '')), 'w'), indent=1)
    print('%s: b d g holds >= 40 ms, voiced share of the hold (mean; holds voiced > 80 %%) and the 0.1-1 kHz level by thirds, dB re the vowels (median)' % tag)
    for name, sel in (('all', lambda r: True), ('fit', lambda r: r['fit']), ('test', lambda r: not r['fit']), ('b', lambda r: r['p'] == 'b'), ('d', lambda r: r['p'] == 'd'), ('g', lambda r: r['p'] == 'g')):
        R = [r for r in rows if sel(r)]
        if not R: continue
        for who in ('man', 'ours'):
            sh = np.array([r[who]['share'] for r in R]); lv = np.median(np.array([r[who]['lev'] for r in R]), 0)
            print('  %-4s %-4s n %2d  share %.2f (%2d > 80 %%)   level %+6.1f %+6.1f %+6.1f   burst %+6.1f' % (name, who, len(R), sh.mean(), int((sh > 0.8).sum()), *lv, np.median([r[who]['burst'] for r in R])))


if __name__ == '__main__':
    if sys.argv[1] == 'holds': holds(sys.argv[2])
    elif sys.argv[1] == 'voiced': voiced(sys.argv[2], '--women' in sys.argv)
    else: {'closed': closed, 'sg': sg}[sys.argv[1]]()
