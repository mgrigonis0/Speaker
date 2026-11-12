"""m1 (plan-2026-11-11 revision 3): what is the vowels' 0.5-2 kHz offset? Measuring only, no body change.

    python3 m1.py balance <tag> [--women]
                                     (a) per vowel token: bands re 100-500 Hz, re 250-500 Hz, re 0.5-2 kHz; ours - man and
                                     man2 - man; by vowel height and by man; with the room tail on our side as well; and
                                     (revision 6) the by-note table: five note bands, slope +- s.e., spread, both references
                                     -> research/runs/<tag>/balance[_women].json, balance_tokens[_women].json
    python3 m1.py bynote <src> ...   the by-note table from stored tokens (<tag>, <tag>:women, s6:A / s6:D / s6:E), no render;
                                     the women's rows get their own note bands (< 270, 270-330, 330-400, 400-470, >= 470 Hz)
    python3 m1.py rule <tag> [--const s6:A] [--prev <tag>]
                                     revision 6, decision 2 on the men's vowels (exit 1 if it breaks)
    python3 m1.py damage             (a) known damage on the men's own files: a 3 kHz low-pass, a +5 dB shelf under 500 Hz
    python3 m1.py harmonics <tag>    (b) H1-H2, H1-A1, A1-A3 per vowel >= 120 ms: ours - man, man2 - man
    python3 m1.py pulse              (c) held aa at 195 Hz, 5.7 / 7.76 cmH2O: OQ, AC and minimum flow, MFDR from v2's ug
    python3 m1.py bw                 (d) the tract's transfer function while voicing (output / glottal flow per harmonic on
                                     an F0 glide across F1): F1 / F2 and their -3 dB widths; the closed-glottis widths beside

Results -> research/runs/m1/<what>.json. Vowel height by label (men's F1, Peterson & Barney 1952 order): close iy ih uw uh
(F1 < 450 Hz, inside the 100-500 Hz reference band), open aa ae ah ao aw ay (F1 > 550 Hz). The rest is "mid".
"""
import os, sys, json
import numpy as np
import human_bench as HB
import yardsticks as Y

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'research', 'runs', 'm1')
CLOSE = {'iy', 'ih', 'uw', 'uh'}
OPEN = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay'}
REFS = {'100-500': (100, 500), '250-500': (250, 500), '0.5-2k': (500, 2000)}
BN = ['0.5-1', '1-2', '2-3', '3-5', '5-8', '8-12']


def height(p):
    return 'close' if p in CLOSE else ('open' if p in OPEN else 'mid')


def tok_bal(S, a, b):
    """one vowel token's middle half: the six bands re each reference (dB)"""
    m = (S.t >= a + 0.25 * (b - a)) & (S.t < b - 0.25 * (b - a))
    if m.sum() < 3: return None
    spec = S.P[:, m].mean(1); f = S.f
    bands = np.array([spec[(f >= lo) & (f < hi)].sum() for lo, hi in Y.BANDS])
    return {r: (10 * np.log10(bands / spec[(f >= lo) & (f < hi)].sum())).tolist() for r, (lo, hi) in REFS.items()}


def sig_file(path, seg, room=False):
    sr, x = HB.read_wav(path)
    if room:
        import room as RM
        x = RM.tail(x, sr); x = x / (np.abs(x).max() + 1e-12)
    return Y.Sig(x, sr, seg)


def man2_sig(J):
    name2 = HB.other_man(J['name'])
    n, k2, a2, b2, seg2 = HB.match_phrase(J['seg'], name2)
    sr, x2 = HB.read_wav(os.path.join(HB.NUS_WAV, name2 + '.wav'))
    s2 = [(a - a2 + HB.LEAD, b - a2 + HB.LEAD, p) for a, b, p in seg2]
    c = int(max(0.0, a2 - HB.LEAD) * sr)
    x2c = np.concatenate([np.zeros(int(max(0.0, HB.LEAD - a2) * sr)), x2[c:int((b2 + 0.25) * sr)]])
    s1 = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
    return Y.Sig(x2c, sr, s2), s2, dict(HB.align(s1, s2))


def tok_lev(S, a, b):
    """the token's level, 100-5000 Hz over its middle half, re the file's vowel median (Sig.ref): s6_probe's level"""
    m = (S.t >= a + 0.25 * (b - a)) & (S.t < b - 0.25 * (b - a))
    if m.sum() < 3: return None
    spec = S.P[:, m].mean(1); f = S.f
    return float(10 * np.log10(spec[(f >= 100) & (f < 5000)].sum() / S.ref))


def tok_note(T, a, b):
    """the singer's note over the token (median of his voiced frames, Hz; 0 if fewer than 3): s6_probe's note"""
    t, f = T; q = (t >= a) & (t < b) & (f > 0)
    return float(np.median(f[q])) if q.sum() >= 3 else 0.0


def balance(tag, women=False):
    """per vowel token >= 60 ms: bands re each reference, level, the man's note; writes research/runs/<tag>/balance*.json
    (m1's own run, tag m1_base, wrote research/runs/m1/: kept there, `damage` reads it)"""
    import bench, pitch_eval as PE
    rows = []
    for f, i in (bench.FULL_W if women else bench.FULL):
        fn = bench.fn_of(f, i, tag); J, seg = Y.load(fn)
        So = sig_file(os.path.join(HB.REN, fn + '.wav'), seg)
        Sr = sig_file(os.path.join(HB.REN, fn + '.wav'), seg, room=True)
        sm, xm = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (J['name'], J['idx'])))
        Sm = Y.Sig(xm, sm, seg); Tm = PE.tr(xm, sm, 2 * HB.f0_hi(f) if women else 500)   # b2_eval's / s6_probe's ceilings
        S2, s2, mp = man2_sig(J)
        for k, (a, b, p) in enumerate(seg):
            if p not in HB.VOWELS or b - a < 0.06: continue
            o, r, m = tok_bal(So, a, b), tok_bal(Sr, a, b), tok_bal(Sm, a, b)
            m2 = tok_bal(S2, *s2[mp[k]][:2]) if k in mp and s2[mp[k]][1] - s2[mp[k]][0] >= 0.06 else None
            if o is None or m is None: continue
            rows.append(dict(file=f, idx=i, man=J['name'].split('_')[0], song=f.split('_')[2], p=p, h=height(p), dur=b - a,
                             a=a, note=tok_note(Tm, a, b), lev_o=tok_lev(So, a, b), lev_m=tok_lev(Sm, a, b),
                             ours=o, room=r, man1=m, man2=m2))
        print('  %s: %d vowels' % (fn, len(rows)), flush=True)
    d = os.path.join(HERE, '..', 'research', 'runs', tag); sfx = '_women' if women else ''
    os.makedirs(d, exist_ok=True)
    json.dump(rows, open(os.path.join(d, 'balance_tokens%s.json' % sfx), 'w'))
    out = summary(rows, d)
    out['by_note'] = bynote(rows, lab=tag + sfx, women=women)
    json.dump(out, open(os.path.join(d, 'balance%s.json' % sfx), 'w'), indent=1)


# ------------------------------------------------------------------ the by-note table (plan revision 6, decision 2)
# The gap ours - man read against the man's note: medians in five note bands, the slope against the note (dB per octave,
# least squares over tokens, +- 1 s.e.) and the spread (p75 - p25), for both references. Replaces "the balance is not worse
# in any band" (revision 3) as 3b's close rule. Note bands and the octave origin (195 Hz = score.F_REF) are s6_probe's.
NOTE_BANDS = ((0, 175, '< 175 Hz'), (175, 195, '175-195'), (195, 230, '195-230'), (230, 270, '230-270'), (270, 1e9, '>= 270'))
# the women's own note bands (plan revision 8, row 1): with the men's, 342 of her 437 tokens fell in '>= 270'. Edges
# hand-picked to split her notes into five bands of usable size; 400-470 holds the close vowels of step 8's lock test.
# The slope is read against log2(note / 195) in both bodies; a slope does not depend on that origin.
NOTE_BANDS_W = ((0, 270, '< 270 Hz'), (270, 330, '270-330'), (330, 400, '330-400'), (400, 470, '400-470'), (470, 1e9, '>= 470'))
COLS = BN + ['level']


def gaps(rows, ref):
    """(notes, gap matrix tokens x 7: six bands re ref + level) over tokens with a note"""
    R = [r for r in rows if r['note'] > 0 and r.get('lev_o') is not None and r.get('lev_m') is not None]
    g = np.array([list(np.array(r['ours'][ref]) - np.array(r['man1'][ref])) + [r['lev_o'] - r['lev_m']] for r in R])
    return np.array([r['note'] for r in R]), g.reshape(-1, 7)


def slope(x, y):
    """least-squares slope of y on x and its standard error (s6_probe's formula)"""
    A = np.c_[x, np.ones(len(x))]; c, res, *_ = np.linalg.lstsq(A, y, rcond=None)
    rss = res[0] if len(res) else float(np.sum((A @ c - y) ** 2))
    return float(c[0]), float(np.sqrt(rss / (len(x) - 2) / np.sum((x - x.mean()) ** 2)))


def bynote(rows, show=True, lab='', women=False):
    out = {}
    for ref in ('100-500', '0.5-2k'):
        nt, g = gaps(rows, ref)
        if not len(g): continue
        x = np.log2(nt / 195.0)
        o = dict(n=len(g), all=np.round(np.median(g, 0), 1).tolist(), bands={})
        for lo, hi, name in (NOTE_BANDS_W if women else NOTE_BANDS):
            q = (nt >= lo) & (nt < hi)
            o['bands'][name] = dict(n=int(q.sum()), median=np.round(np.median(g[q], 0), 1).tolist() if q.any() else None)
        sl = [slope(x, g[:, j]) for j in range(7)]
        o['slope'] = [round(s, 2) for s, e in sl]; o['se'] = [round(e, 2) for s, e in sl]
        o['spread'] = np.round(np.percentile(g, 75, 0) - np.percentile(g, 25, 0), 1).tolist()
        m2 = [np.array(r['man2'][ref]) - np.array(r['man1'][ref]) for r in rows if r.get('man2') is not None]
        o['men_p75_abs'] = np.round(np.percentile(np.abs(np.array(m2)), 75, 0), 1).tolist() if m2 else None
        out[ref] = o
        if show:
            print('\n== %s by the %s note, reference %s: median ours - %s, dB' % (lab, 'singer\'s' if women else 'man\'s', ref,
                                                                              'singer' if women else 'man'))
            print('%-18s %4s ' % ('', 'n') + ' '.join('%6s' % c for c in COLS))
            print('%-18s %4d ' % ('all', o['n']) + ' '.join('%+6.1f' % v for v in o['all']))
            for name, b in o['bands'].items():
                if b['median']: print('%-18s %4d ' % (name, b['n']) + ' '.join('%+6.1f' % v for v in b['median']))
            print('%-18s      ' % 'slope dB/oct' + ' '.join('%+6.1f' % v for v in o['slope']))
            print('%-18s      ' % ' +- 1 s.e.' + ' '.join('%6.1f' % v for v in o['se']))
            print('%-18s      ' % 'spread p75-p25' + ' '.join('%6.1f' % v for v in o['spread']))
            if o['men_p75_abs']: print('%-18s      ' % ('women p75 |w2-w|' if women else 'men p75 |m2-m|') + ' '.join('%6.1f' % v for v in o['men_p75_abs']))
    return out


def load_rows(src):
    """rows from a stored source: '<tag>' (runs/<tag>/balance_tokens.json), '<tag>:women' (balance_tokens_women.json)
    or 's6:<row>' (s6_probe's tokens.json; its
    bands are re 100-500 Hz, the 0.5-2 kHz reference is derived from them: the two bands' power sum)"""
    if src.startswith('s6:'):
        R = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 's6', 'tokens.json'))); row = src[3:]; rows = []
        def refs(v):
            b = np.array(v[:6]); r2 = 10 * np.log10(10 ** (b[0] / 10) + 10 ** (b[1] / 10))
            return {'100-500': b.tolist(), '0.5-2k': (b - r2).tolist()}
        for r in R:
            for t in r['rows'][row]:
                if t['p'] in ('m', 'n', 'ng'): continue
                rows.append(dict(file=r['name'], idx=r['idx'], p=t['p'], a=t['a'], note=t['note'], lev_o=t['o'][6], lev_m=t['m'][6],
                                 ours=refs(t['o']), man1=refs(t['m']), man2=None))
        return rows
    tag, _, w = src.partition(':')
    return json.load(open(os.path.join(HERE, '..', 'research', 'runs', tag, 'balance_tokens%s.json' % ('_women' if w else ''))))


def rule(tag, const='s6:A', prev=None, ref='100-500'):
    """revision 6, decision 2, on the men's vowels (re 100-500 Hz, as decided): per band the slope no further from zero than
    at constant pressure by more than one s.e. (the tag's), the spread not wider by > 1 dB, the median inside the men's own
    spread (m1's p75 |man2 - man|); with prev (a step not meant to move the men): every median within +-1 dB of prev"""
    men = json.load(open(os.path.join(OUT, 'balance.json')))[ref]['men_p75_abs'] + [None]
    T, C = bynote(load_rows(tag), False)[ref], bynote(load_rows(const), False)[ref]
    P = bynote(load_rows(prev), False)[ref] if prev else None
    ok = True
    print('rule (revision 6) on %s against %s%s, re %s' % (tag, const, ', prev ' + prev if prev else '', ref))
    print('%-8s %14s %14s %12s %12s %8s %8s' % ('band', 'slope', 'const', 'spread', 'const', 'median', 'men'))
    for j, c in enumerate(COLS):
        s_ok = abs(T['slope'][j]) <= abs(C['slope'][j]) + T['se'][j]
        w_ok = T['spread'][j] <= C['spread'][j] + 1.0
        m_ok = men[j] is None or abs(T['all'][j]) <= men[j]
        p_ok = P is None or abs(T['all'][j] - P['all'][j]) <= 1.0
        ok &= s_ok and w_ok and m_ok and p_ok
        print('%-8s %+6.1f+-%.1f %s %+11.1f %10.1f %s %10.1f %+8.1f %s %6s%s' % (
            c, T['slope'][j], T['se'][j], ' ' if s_ok else '!', C['slope'][j], T['spread'][j], ' ' if w_ok else '!', C['spread'][j],
            T['all'][j], ' ' if m_ok else '!', '' if men[j] is None else '%.1f' % men[j],
            '' if P is None else '   prev %+5.1f%s' % (P['all'][j], '' if p_ok else ' !')))
    print('rule', 'holds' if ok else 'BREAKS')
    return ok


def summary(rows, outdir=OUT):
    out = {}
    def med(sel, side, ref):
        v = [np.array(r[side][ref]) - np.array(r['man1'][ref]) for r in sel if r[side] is not None]
        return (np.round(np.median(v, 0), 1).tolist(), len(v)) if v else (None, 0)
    for ref in REFS:
        print('\n== reference %s: median over vowel tokens, dB (n)' % ref)
        print('%-22s ' % '' + ' '.join('%6s' % b for b in BN))
        for grp, sel in [('all', rows)] + [(h, [r for r in rows if r['h'] == h]) for h in ('close', 'mid', 'open')] + \
                        [('man ' + m, [r for r in rows if r['man'] == m]) for m in sorted({r['man'] for r in rows})]:
            for side, lab in (('ours', 'ours-man'), ('room', 'ours+room-man'), ('man2', 'man2-man')):
                v, n = med(sel, side, ref)
                if v is None: continue
                print('%-8s %-13s ' % (grp, lab) + ' '.join('%+6.1f' % x for x in v) + '  (%d)' % n)
                out.setdefault(ref, {}).setdefault(grp, {})[lab] = dict(median=v, n=n)
        # spread of the men per band: p75 |man2 - man|
        v = np.array([np.array(r['man2'][ref]) - np.array(r['man1'][ref]) for r in rows if r['man2'] is not None])
        out[ref]['men_p75_abs'] = np.round(np.percentile(np.abs(v), 75, 0), 1).tolist()
        print('men p75 |man2-man|     ' + ' '.join('%6.1f' % x for x in out[ref]['men_p75_abs']))
    # the share of tokens with ours above the man in 0.5-1 and 1-2 re 100-500, by height
    for h in ('close', 'mid', 'open'):
        sel = [r for r in rows if r['h'] == h]
        d = np.array([np.array(r['ours']['100-500']) - np.array(r['man1']['100-500']) for r in sel])
        out.setdefault('share_above', {})[h] = np.round(np.mean(d > 0, 0), 2).tolist()
    print('\nshare ours > man (re 100-500):', out['share_above'])
    if outdir == OUT: json.dump(out, open(os.path.join(OUT, "balance.json"), "w"), indent=1)
    return out


def damage():
    """the two damages on the men's own files; per token, flagged when |damaged - man| > the men's p75 for that band"""
    import bench
    from scipy.signal import butter, sosfiltfilt
    bal = json.load(open(os.path.join(OUT, 'balance.json')))
    res = {}
    for name, fx in (('lp3k', lambda x, sr: sosfiltfilt(butter(4, 3000, 'low', fs=sr, output='sos'), x)),
                     ('shelf500', lambda x, sr: x + (10 ** (5 / 20) - 1) * sosfiltfilt(butter(4, 500, 'low', fs=sr, output='sos'), x))):
        D = {ref: [] for ref in REFS}
        for f, i in bench.FULL:
            J, seg = Y.load(bench.fn_of(f, i, 'r41'))
            sr, x = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (J['name'], J['idx'])))
            Sm, Sd = Y.Sig(x, sr, seg), Y.Sig(fx(x, sr), sr, seg)
            for a, b, p in seg:
                if p not in HB.VOWELS or b - a < 0.06: continue
                m, d = tok_bal(Sm, a, b), tok_bal(Sd, a, b)
                if m is None: continue
                for ref in REFS: D[ref].append(np.array(d[ref]) - np.array(m[ref]))
        for ref in REFS:
            v = np.array(D[ref]); thr = np.array(bal[ref]['men_p75_abs'])
            res.setdefault(name, {})[ref] = dict(median=np.round(np.median(v, 0), 1).tolist(),
                                                 flagged=np.round(np.mean(np.abs(v) > thr, 0), 2).tolist())
            print('%-9s re %-8s change %s  flagged %s' % (name, ref, res[name][ref]['median'], res[name][ref]['flagged']))
    json.dump(res, open(os.path.join(OUT, 'damage.json'), 'w'), indent=1)


# ------------------------------------------------------------------ (b) harmonics
def harm(x, sr, a, b, f0):
    """H1, H2 and the strongest harmonic in 300-1000 Hz (A1) and in 2-3.5 kHz (A3), dB, from a 4-period-Hann spectrum
    of the token's middle half averaged; f0 = the man's median pitch on the token"""
    seg = x[int((a + 0.25 * (b - a)) * sr):int((b - 0.25 * (b - a)) * sr)]
    n = int(4 * sr / f0)
    if len(seg) < n + 10: return None
    w = np.hanning(n); nf = 1 << 16; S = 0
    for s in range(0, len(seg) - n, n // 4):
        S = S + np.abs(np.fft.rfft(seg[s:s + n] * w, nf)) ** 2
    fr = np.fft.rfftfreq(nf, 1 / sr); L = 10 * np.log10(S + 1e-30)
    def hk(k):
        m = (fr > (k - 0.3) * f0) & (fr < (k + 0.3) * f0); return float(L[m].max()), float(fr[m][np.argmax(L[m])])
    H1, H2 = hk(1)[0], hk(2)[0]
    ks1 = [k for k in range(1, 40) if 300 <= k * f0 <= 1000]; ks3 = [k for k in range(1, 80) if 2000 <= k * f0 <= 3500]
    if not ks1 or not ks3: return None
    A1 = max(hk(k)[0] for k in ks1); A3 = max(hk(k)[0] for k in ks3)
    return dict(H1H2=H1 - H2, H1A1=H1 - A1, A1A3=A1 - A3)


def harmonics(tag):
    import bench, parselmouth
    rows = []
    for f, i in bench.FULL:
        fn = bench.fn_of(f, i, tag); J, seg = Y.load(fn)
        sr, xo = HB.read_wav(os.path.join(HB.REN, fn + '.wav'))
        _, xm = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (J['name'], J['idx'])))
        S2, s2, mp = man2_sig(J); x2 = S2.x
        pm = parselmouth.Sound(xm, sr).to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=500)
        p2 = parselmouth.Sound(x2, sr).to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=500)
        po = parselmouth.Sound(xo, sr).to_pitch(time_step=0.005, pitch_floor=70, pitch_ceiling=500)
        def f0med(P, a, b):
            t = P.xs(); v = P.selected_array['frequency']; m = (t > a + 0.25 * (b - a)) & (t < b - 0.25 * (b - a)) & (v > 0)
            return float(np.median(v[m])) if m.sum() >= 4 else 0.0
        for k, (a, b, p) in enumerate(seg):
            if p not in HB.VOWELS or b - a < 0.12: continue
            fm, fo = f0med(pm, a, b), f0med(po, a, b)
            if fm <= 0 or fo <= 0 or abs(1200 * np.log2(fo / fm)) > 100: continue     # same note only
            o, m = harm(xo, sr, a, b, fo), harm(xm, sr, a, b, fm)
            m2 = None
            if k in mp and s2[mp[k]][1] - s2[mp[k]][0] >= 0.12:
                a2, b2 = s2[mp[k]][:2]; f2 = f0med(p2, a2, b2)
                if f2 > 0: m2 = harm(x2, sr, a2, b2, f2)
            if o and m: rows.append(dict(man=J['name'].split('_')[0], p=p, h=height(p), f0=fm, ours=o, man1=m, man2=m2))
        print('  %s: %d vowels' % (fn, len(rows)), flush=True)
    out = {}
    for grp, sel in [('all', rows)] + [(h, [r for r in rows if r['h'] == h]) for h in ('close', 'mid', 'open')]:
        for side in ('ours', 'man2'):
            for k in ('H1H2', 'H1A1', 'A1A3'):
                v = [r[side][k] - r['man1'][k] for r in sel if r[side]]
                if v: out.setdefault(grp, {}).setdefault(side, {})[k] = dict(median=round(float(np.median(v)), 1), n=len(v),
                                                                             p75abs=round(float(np.percentile(np.abs(v), 75)), 1))
        for k in ('H1H2', 'H1A1', 'A1A3'):
            out[grp].setdefault('absolute', {})[k] = dict(ours=round(float(np.median([r['ours'][k] for r in sel])), 1),
                                                          man=round(float(np.median([r['man1'][k] for r in sel])), 1))
    print(json.dumps(out, indent=1))
    json.dump(dict(summary=out, rows=rows), open(os.path.join(OUT, 'harmonics.json'), 'w'))


# ------------------------------------------------------------------ (c) pulse, (d) transfer function
def held(shape, f0, P0, dur=1.0, f0_end=None):
    import v2, score as SC
    T = SC.targets(); x = T[shape]
    A, L = SC.frame_areas(x, 47); nf = int(dur * v2.CPS); N = int(nf / v2.CPS * v2.FS)
    f = np.full(nf, float(f0)) if f0_end is None else np.geomspace(f0, f0_end, nf)
    y, ug, ag = v2.synth(np.repeat(A[None], nf, 0), np.full(nf, L), np.zeros(nf), np.ones(nf), f, v2.lung(N, P0))
    return y, ug, ag, A, L


def pulse():
    import v2
    out = {}
    for P0 in (5.7, 7.76):
        for f0 in (130.0, 195.0):
            y, ug, ag, A, L = held('aa', f0, P0)
            u = ug[int(0.6 * v2.FS):int(0.95 * v2.FS)]
            # periods from the flow's own minima (closures)
            import parselmouth
            p = parselmouth.Sound(np.asarray(y[int(0.6 * 44100):int(0.95 * 44100)], float), 44100).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=600)
            fv = p.selected_array['frequency']; F = float(np.median(fv[fv > 0])) if (fv > 0).any() else 0
            T = int(v2.FS / F) if F else 1
            du = np.diff(u) * v2.FS
            ac = float(u.max() - u.min()); mn = float(np.percentile(u, 2))
            oq = float(np.mean(u > mn + 0.1 * ac))       # open: flow above minimum + 10 % of AC (declared definition)
            mfdr = float(-np.percentile(du, 0.2)) / 1000.0     # cm3/s^2 -> L/s^2
            out['P%.2f_f%d' % (P0, f0)] = dict(F0=round(F, 1), AC=round(ac), min=round(mn), mean=round(float(u.mean())), OQ=round(oq, 2), MFDR=round(mfdr))
            print(P0, f0, out['P%.2f_f%d' % (P0, f0)], flush=True)
    out['human'] = dict(ref='PMC10497319 Table V, participant S2 (map 04)', Psub=7.76, F0=133, AC=507, OQ=0.63, MFDR=544, min=23)
    os.makedirs(OUT, exist_ok=True); json.dump(out, open(os.path.join(OUT, 'pulse.json'), 'w'), indent=1)


def tf(y, ug, f_lo, f_hi, sr=44100):
    """output / (j w Ug) per harmonic on a glide: (f, dB) points"""
    import v2
    from scipy.signal import resample_poly
    u = resample_poly(ug, 1, 4); n = min(len(u), len(y)); u, yy = u[:n], np.asarray(y[:n], float)
    pts = []; win = int(0.06 * sr)
    import parselmouth
    P = parselmouth.Sound(yy, sr).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=700)
    for s in range(int(0.5 * sr), n - win, win // 2):
        t = (s + win / 2) / sr; F = P.get_value_at_time(t)
        if not F or np.isnan(F): continue
        w = np.hanning(win); nf = 1 << 15
        Yf = np.fft.rfft(yy[s:s + win] * w, nf); Uf = np.fft.rfft((u[s:s + win] - u[s:s + win].mean()) * w, nf)
        fr = np.fft.rfftfreq(nf, 1 / sr)
        for k in range(1, 40):
            fk = k * F
            if fk > f_hi: break
            if fk < f_lo: continue
            j = int(round(fk / fr[1])); j = j - 2 + int(np.argmax(np.abs(Uf[j - 2:j + 3])))
            pts.append((float(fr[j]), float(20 * np.log10(np.abs(Yf[j]) / (np.abs(Uf[j]) * 2 * np.pi * fr[j] + 1e-30)))))
    return np.array(pts)


def peaks(pts, lo, hi, step=10.0):
    """bin the points, smooth over 30 Hz, the peak in [lo, hi) and its -3 dB width (Hz)"""
    e = np.arange(lo, hi + step, step); c = 0.5 * (e[1:] + e[:-1])
    v = np.array([np.median(pts[(pts[:, 0] >= a) & (pts[:, 0] < b), 1]) if ((pts[:, 0] >= a) & (pts[:, 0] < b)).sum() else np.nan
                  for a, b in zip(e[:-1], e[1:])])
    ok = ~np.isnan(v); v = np.interp(c, c[ok], v[ok]); v = np.convolve(v, np.ones(3) / 3, 'same')
    k = int(np.argmax(v[1:-1])) + 1; h = v[k] - 3
    i = k
    while i > 0 and v[i] > h: i -= 1
    j = k
    while j < len(v) - 1 and v[j] > h: j += 1
    return dict(F=round(float(c[k])), B=round(float(c[j] - c[i])), edge=bool(i == 0 or j == len(v) - 1))


def bw():
    import v2
    out = {}
    for shape, (f0a, f0b), F1rng, F2rng in (('aa', (110, 320), (500, 850), (900, 1500)), ('ii', (100, 260), (200, 450), (1700, 2600)),
                                           ('uu', (100, 260), (220, 480), (600, 1200))):
        for P0 in (5.7, 7.76):
            y, ug, ag, A, L = held(shape, f0a, P0, dur=3.0, f0_end=f0b)
            pts = tf(y, ug, 150, 3000)
            r = dict(F1=peaks(pts, *F1rng), F2=peaks(pts, *F2rng), n=len(pts))
            out['%s_P%.2f' % (shape, P0)] = r; print(shape, P0, r, flush=True)
        o = v2.impulse(A, L)
        out['%s_closed' % shape] = v2.peaks_bw(o, 3000); print(shape, 'closed glottis', out['%s_closed' % shape], flush=True)
    os.makedirs(OUT, exist_ok=True); json.dump(out, open(os.path.join(OUT, 'bw.json'), 'w'), indent=1)


if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'balance': balance(sys.argv[2], '--women' in sys.argv)
    elif w == 'summary': summary(json.load(open(os.path.join(OUT, 'balance_tokens.json'))))
    elif w == 'bynote':                     # from stored tokens, no render: m1.py bynote <tag | s6:A | s6:D> ...
        for src in sys.argv[2:]: bynote(load_rows(src), lab=src, women=src.endswith(':women'))
    elif w == 'rule':                       # m1.py rule <tag> [--const s6:A] [--prev <tag>]
        a = sys.argv[2:]; kw = {k[2:]: a[a.index(k) + 1] for k in ('--const', '--prev') if k in a}
        sys.exit(0 if rule(a[0], **kw) else 1)
    elif w == 'damage': damage()
    elif w == 'harmonics': harmonics(sys.argv[2])
    elif w == 'pulse': pulse()
    elif w == 'bw': bw()
