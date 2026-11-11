"""S6 probe (plan revision 6, 2026-11-11): is the breath's brightening the men's own? Per vowel token, ours - man against
the man's note. Map on, one ear pass (row D = b2_ear1; the second pass moves no band by > 0.3 dB). Renders in memory;
`run` writes only research/runs/s6/tokens.json (per token: note, lung pressure, ours / man bands + level, cents).

    python3 s6_probe.py run [fast|full] [rows ...]   A constant 5.7 cmH2O (= b2_map1)
                                                     D revision 5's breath: the rise above the reference note only
                                                     E the published rule both ways, floor 4.5 cmH2O (the map's lowest row)
    python3 s6_probe.py read [file]                  the tables of research/runs/s6/note.md
    python3 s6_probe.py held                         model only: held aa / eh / ii, 130-290 Hz, 5.7 against the rule
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'research', 'runs', 's6', 'tokens.json')     # stored: `read` needs no render
NPASS = int(os.environ.get('S6_NPASS', '1'))


def _mods():
    import cfg  # noqa: F401
    import v2, score as SC, human_bench as HB, bench, yardsticks as Y, pitch_eval as PE
    return v2, SC, HB, bench, Y, PE

def bf_E(f0_frames, cps):
    v2, SC = _mods()[:2]                  # the rule falling below the reference note too, floor 4.5, cap 15
    f = np.asarray(f0_frames, float).copy(); ok = f > 0; f = np.interp(np.arange(len(f)), np.nonzero(ok)[0], f[ok])
    lf = np.log2(f); k = max(1, int(SC.BREATH_TAU * cps)); pad = np.r_[np.full(k, lf[0]), lf, np.full(k, lf[-1])]
    lf = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]
    return np.clip(5.7 * 2.0 ** (SC.BREATH_S * (lf - np.log2(SC.F_REF / v2.FOLD_L))), 4.5, 15.0)

def tok(S, a, b):
    Y = _mods()[4]
    m = (S.t >= a + 0.25 * (b - a)) & (S.t < b - 0.25 * (b - a))
    if m.sum() < 3: return None
    spec = S.P[:, m].mean(1); f = S.f; r = spec[(f >= 100) & (f < 500)].sum()
    bands = [float(10 * np.log10(spec[(f >= lo) & (f < hi)].sum() / r)) for lo, hi in Y.BANDS]
    lev = float(10 * np.log10(spec[(f >= 100) & (f < 5000)].sum() / S.ref))
    return bands + [lev]

def one(arg):
    name, idx, rows = arg
    v2, SC, HB, bench, Y, PE = _mods(); REAL_BF = SC.breath_frames
    SC.PITCHMAP = True
    t0, t1, seg0 = HB.phrases(name)[idx]; tl = SC.timeline
    SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg0)
    try: art = SC.build([], v2.CPS)
    finally: SC.timeline = tl
    cps = v2.CPS; nf = len(art['lens']); N = int(nf / cps * v2.FS); fr = np.arange(nf)
    sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
    fm = HB.pitch_track(x, sr, t0, t1, cps, hi=HB.f0_hi(name))
    f0 = np.full(nf, fm[0]); i0 = int(HB.LEAD * cps); n = min(len(fm), nf - i0); f0[i0:i0 + n] = fm[:n]; f0[i0 + n:] = fm[n - 1]
    man = np.concatenate([np.zeros(int(max(0.0, HB.LEAD - t0) * sr)), x[int(max(0.0, t0 - HB.LEAD) * sr):int((t1 + 0.25) * sr)]]).astype(float)
    man = man / (np.abs(man).max() + 1e-12)
    off = HB.LEAD - seg0[0][0]; seg = [(a + off, b + off, p) for a, b, p in seg0]
    Tm = PE.tr(man, sr, 500); Sm = Y.Sig(man, sr, seg)
    areas = np.asarray(art['aopen'], float)
    hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    out = dict(name=name, idx=idx, rows={})
    for row in rows:
        SC.BREATH_P = 0.0 if row == 'A' else 5.7; SC.breath_frames = bf_E if row == 'E' else REAL_BF
        Pf = SC.breath_frames(f0, cps) if SC.BREATH_P > 0 else np.full(nf, 5.7)
        Pl = SC.breath(f0, cps, N) if SC.BREATH_P > 0 else v2.lung(N, 5.7)
        go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f, Pl, teeth=art['teeth'], holds=hv)
        cmd = SC.pitch_command(f0, areas, art['lens'], cps)
        (y, ug, ag), _ = SC.ear(go, cmd, f0, (fr >= i0) & (fr < i0 + n), cps, HB.f0_hi(name), n=NPASS)
        y = np.asarray(y, float); y = y / (np.abs(y).max() + 1e-12)
        So = Y.Sig(y, 44100, seg); To = PE.tr(y, 44100, 500); D = Y.pitch_diff(seg, To, Tm); T = []
        for k, (a, b, p) in enumerate(seg):
            if not (p in HB.VOWELS or p in ('m', 'n', 'ng')) or b - a < 0.06: continue
            o, m = tok(So, a, b), tok(Sm, a, b)
            if o is None or m is None: continue
            t, f = Tm; q = (t >= a) & (t < b) & (f > 0); note = float(np.median(f[q])) if q.sum() >= 3 else 0.0
            to, fo = To; qo = (to >= a + 0.2 * (b - a)) & (to < b - 0.2 * (b - a)); vo = float(np.mean(fo[qo] > 0)) if qo.any() else 0.0
            c = D.get(('pitch', k))
            T.append(dict(p=p, a=a, dur=b - a, note=note, P=float(np.mean(Pf[int(a * cps):max(int(a * cps) + 1, int(b * cps))])),
                          o=o, m=m, cents=None if c is None else c['cents'], voiced=vo))
        out['rows'][row] = T
    SC.breath_frames = REAL_BF
    return out


def read(path):
    R = json.load(open(path)); BN = ['0.5-1', '1-2', '2-3', '3-5', '5-8', '8-12', 'level']
    V = {'iy','ih','uw','uh','aa','ae','ah','ao','aw','ay','eh','er','ey','ow','oy'}
    rows = sorted(R[0]['rows'])
    def toks(row, sel=lambda t: True, nas=False):
        return [t for r in R for t in r['rows'][row] if (t['p'] in ('m','n','ng')) == nas and t['note'] > 0 and sel(t)]
    def gap(T): return np.array([np.array(t['o']) - np.array(t['m']) for t in T])
    def line(lab, T):
        g = gap(T); print('%-34s n %3d  ' % (lab, len(T)) + ' '.join('%+5.1f' % x for x in np.median(g, 0)))
    print('median ours - man per vowel token (bands re 100-500 Hz; level re the phrase\'s vowel median)\n' + ' ' * 43 + '  '.join(BN))
    for row in rows:
        line(row + ' all', toks(row))
        for lab, sel in (('< 175 Hz', lambda t: t['note'] < 175), ('175-195', lambda t: 175 <= t['note'] < 195), ('195-230', lambda t: 195 <= t['note'] < 230),
                         ('230-270', lambda t: 230 <= t['note'] < 270), ('>= 270', lambda t: t['note'] >= 270)):
            T = toks(row, sel); line('%s %-9s P %.1f' % (row, lab, np.median([t['P'] for t in T])), T)
    print('\nslope of (ours - man) against the note, dB per octave (least squares, all vowel tokens; +- 1 s.e.)')
    for row in rows:
        T = toks(row); x = np.log2(np.array([t['note'] for t in T]) / 195.0); g = gap(T); s = []
        for j in range(7):
            A = np.c_[x, np.ones(len(x))]; c, res, *_ = np.linalg.lstsq(A, g[:, j], rcond=None)
            se = np.sqrt(res[0] / (len(x) - 2) / np.sum((x - x.mean()) ** 2)); s.append('%+5.1f±%.1f' % (c[0], se))
        print(row, ' '.join(s))
    print('\nthe men themselves and ours alone: slope of the token\'s own value against the note, dB per octave')
    T = toks(rows[0]); x = np.log2(np.array([t['note'] for t in T]) / 195.0)
    print('man ', ' '.join('%+5.1f' % np.polyfit(x, np.array([t['m'][j] for t in T]), 1)[0] for j in range(7)))
    for row in rows:
        T = toks(row); x = np.log2(np.array([t['note'] for t in T]) / 195.0)
        print('ours', row, ' '.join('%+5.1f' % np.polyfit(x, np.array([t['o'][j] for t in T]), 1)[0] for j in range(7)))
    print('\nspread of the gap over tokens (p75 - p25), dB')
    for row in rows:
        g = gap(toks(row)); print(row, ' '.join('%5.1f' % (np.percentile(g[:, j], 75) - np.percentile(g[:, j], 25)) for j in range(7)))
    print('\nper token, row - A (median): below / above the reference note')
    A = {(r['name'], r['idx'], t['a']): t for r in R for t in r['rows']['A']}
    for row in rows[1:]:
        for lab, sel in (('< 195', lambda t: t['note'] < 195), ('>= 195', lambda t: t['note'] >= 195)):
            d = np.array([np.array(t['o']) - np.array(A[(r['name'], r['idx'], t['a'])]['o']) for r in R for t in r['rows'][row]
                          if t['p'] not in ('m','n','ng') and t['note'] > 0 and sel(t) and (r['name'], r['idx'], t['a']) in A])
            print('%s %-7s n %3d  ' % (row, lab, len(d)) + ' '.join('%+5.1f' % v for v in np.median(d, 0)))
    print('\nby song group and man (all vowel tokens, median gap)')
    for row in rows:
        for lab, f in (('fit 05/11', lambda r: r['name'].split('_')[2] in ('05', '11')), ('test 15/20', lambda r: r['name'].split('_')[2] in ('15', '20'))):
            T = [t for r in R if f(r) for t in r['rows'][row] if t['p'] not in ('m','n','ng') and t['note'] > 0]; line(row + ' ' + lab, T)
        for man in ('JLEE', 'VKOW', 'JTAN'):
            T = [t for r in R if r['name'].startswith(man) for t in r['rows'][row] if t['p'] not in ('m','n','ng') and t['note'] > 0]; line(row + ' ' + man, T)
    print('\npitch (vowels >= 80 ms): failing > 50 cents or silent')
    for row in rows:
        for lab, sel in (('all', lambda t: True), ('< 150 Hz', lambda t: t['note'] < 150), ('150-195', lambda t: 150 <= t['note'] < 195), ('>= 195', lambda t: t['note'] >= 195)):
            T = [t for t in toks(row, sel) if t['dur'] >= 0.08]; c = [t['cents'] for t in T]
            bad = sum(1 for v in c if v is None or abs(v) > 50)
            print('%s %-8s n %3d failing %4.1f %%  median %+.0f cents' % (row, lab, len(T), 100 * bad / max(1, len(T)), np.median([v for v in c if v is not None])))
    print('\nnasals (m n ng): median gap, and ng per token (level ours / man, voiced share)')
    for row in rows:
        line(row + ' m n ng', toks(row, nas=True))
    for r in R:
        for i, t in enumerate(r['rows'][rows[0]]):
            if t['p'] == 'ng':
                print(r['name'], r['idx'], '%.2f s %.0f ms note %.0f |' % (t['a'], 1000 * t['dur'], t['note']),
                      ' | '.join('%s P %.1f lev %+.1f (man %+.1f) 3-5k %+.1f (man %+.1f) 5-8k %+.1f (man %+.1f) voiced %.2f' % (
                          row, u['P'], u['o'][6], u['m'][6], u['o'][3], u['m'][3], u['o'][4], u['m'][4], u['voiced']) for row in rows for u in [r['rows'][row][i]]))


def held_table():
    import sv_fit, pitch_map2 as PM
    from scipy.signal import welch
    v2, SC = _mods()[:2]
    BANDS = [(100, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, 5000), (5000, 8000), (8000, 12000)]
    T = SC.targets()
    def held(sh, note, P0, dur=1.0):
        A, L = SC.frame_areas(T[sh], 47); nf = int(dur * v2.CPS); N = int(nf / v2.CPS * v2.FS)
        F1 = float(sv_fit.formants4(A, L)[0]); cmd = PM.command(np.full(nf, float(note)), np.full(nf, P0), np.full(nf, F1))
        for _ in range(3):
            y, ug, ag = v2.synth(np.repeat(A[None], nf, 0), np.full(nf, L), np.zeros(nf), np.ones(nf), cmd, v2.lung(N, P0))
            u = ug[int(0.55 * v2.FS):int(0.95 * v2.FS)]; u = u - u.mean(); n = 1 << 18
            S = np.abs(np.fft.rfft(u * np.hanning(len(u)), n)); f = np.fft.rfftfreq(n, 1 / v2.FS); m = (f > 70) & (f < 500); F = float(f[m][np.argmax(S[m])])
            cmd = cmd * np.clip(note / F, 0.8, 1.25)
        ug_ = ug[int(0.55 * v2.FS):int(0.95 * v2.FS)]; du = np.diff(ug_) * v2.FS
        seg = np.asarray(y[int(0.55 * 44100):int(0.95 * 44100)], float); f, Pxx = welch(seg, 44100, nperseg=4096)
        lv = [10 * np.log10(Pxx[(f >= lo) & (f < hi)].sum() + 1e-30) for lo, hi in BANDS]
        tot = 10 * np.log10(Pxx[(f >= 100) & (f < 5000)].sum() + 1e-30)
        return F, tot, [x - lv[0] for x in lv[1:]], float(ug_.max() - ug_.min()), float(-du.min()) / 1000
    for sh in ('aa', 'eh', 'ii'):
        print(sh, ' note  P    F0   level | 0.5-1  1-2  2-3  3-5  5-8 8-12 | AC flow  MFDR/AC per ms')
        ref = None
        for note in (130, 160, 195, 230, 260, 290):
            for P in sorted({5.7, round(max(5.7, 5.7 * note / 195.0), 2)}):
                F, tot, b, ac, mf = held(sh, note, P)
                if ref is None: ref = tot
                print('    %4d %4.1f %6.1f %+6.1f | ' % (note, P, F, tot - ref) + ' '.join('%+5.1f' % x for x in b) + ' | %4.0f  %.2f' % (ac, mf / max(ac, 1e-9)))


if __name__ == '__main__':
    a = sys.argv[1:]; what = a[0] if a else 'read'
    if what == 'run':
        from concurrent.futures import ProcessPoolExecutor
        bench = _mods()[3]
        ph = bench.FULL if 'full' in a else bench.FAST; rows = [r for r in a if r in list('ADE')] or ['A', 'D']
        with ProcessPoolExecutor(2) as ex:
            R = list(ex.map(one, [(f, i, rows) for f, i in ph]))
        json.dump(R, open(OUT, 'w')); read(OUT)
    elif what == 'held':
        held_table()
    else:
        read(a[1] if len(a) > 1 else OUT)
