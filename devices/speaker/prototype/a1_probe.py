"""a1 (runs/a1): the breath noise after p t k and in h -- where the 25 dB between them comes from. Measuring only.

    python3 a1_probe.py align <tag> [--women]   p t k of a rendered row: the release of ours and of the singer (the same
                                                detector), the breath 10-40 ms after the singer's release (P1's window)
                                                and after each voice's own, the voice onset time of both -> runs/a1/align_<tag>.json
    python3 a1_probe.py inside <file> <idx> ... one phrase rendered in memory: the glottal flow, opening and aspiration
                                                source through every h and p t k (the body's own state)
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, yardsticks as Y

OUT = os.path.join(bench.RUNS, 'a1'); os.makedirs(OUT, exist_ok=True)
PTK = ('p', 't', 'k')
DET = os.environ.get('A1_DET', 'C')      # the release detector of `align`: C (the largest 6 ms rise; validated on ours) or A


def vot(T, tr, b):
    """first voiced pitch frame from the release on (s after the release); None if none within 150 ms"""
    t, f = T; m = (t >= tr) & (t < tr + 0.15) & (f > 0)
    return float(t[m][0] - tr) if m.any() else None


def align(tag, women=False):
    R = []
    for f, i in (bench.FULL_W if women else bench.FULL):
        fn = bench.fn_of(f, i, tag)
        if not os.path.exists(os.path.join(HB.REN, fn + '.wav')): continue      # a row on some songs only
        J, seg = Y.load(fn)
        so, xo = HB.read_wav(os.path.join(HB.REN, fn + '.wav')); sm, xm = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (f, i)))
        O, M = Y.Sig(xo, so, seg), Y.Sig(xm, sm, seg); To, Tm = Y.pitch_track(xo, so), Y.pitch_track(xm, sm)
        for k, (a, b, p) in enumerate(seg):
            if p not in PTK or b - a < 0.03: continue
            trm, tro = (rel_alt(M, a, b)[1], rel_alt(O, a, b)[1]) if DET == 'C' else (Y.release_time(M, a, b), Y.release_time(O, a, b))
            r = dict(file=f, phrase=i, phone=p, dur=b - a, rel_m=trm - a, rel_o=tro - a, rel_plan=HB.REL_FRAC[p.upper()] * (b - a),
                     vot_m=vot(Tm, trm, b), vot_o=vot(To, tro, b), nxt=seg[k + 1][2] if k + 1 < len(seg) else '-')
            for S, w, own in ((O, 'o', tro), (M, 'm', trm)):
                for nm, t0 in (('s', trm), ('own', own)):
                    r['%s_lo_%s' % (w, nm)] = S.db(S.band(300, 3000), t0 + 0.01, t0 + 0.04)
                    r['%s_hi_%s' % (w, nm)] = S.db(S.band(3000, 8000), t0 + 0.01, t0 + 0.04)
                r[w + '_burst'] = S.db(S.band(3000, 8000), own - 0.002, own + 0.008)
            R.append(r)
    json.dump(R, open(os.path.join(OUT, 'align_%s%s.json' % (tag, '_women' if women else '')), 'w'), indent=1)
    med = lambda v: float(np.median([x for x in v if x is not None]))
    print('%s: p t k >= 30 ms, n %d. Medians.' % (tag, len(R)))
    for name, sel in (('all', lambda r: True), ('p', lambda r: r['phone'] == 'p'), ('t', lambda r: r['phone'] == 't'), ('k', lambda r: r['phone'] == 'k'),
                      ('before a vowel', lambda r: r['nxt'] in HB.VOWELS), ('not before a vowel', lambda r: r['nxt'] not in HB.VOWELS)):
        g = [r for r in R if sel(r)]
        if not g: continue
        d = np.array([r['rel_o'] - r['rel_m'] for r in g]) * 1000
        print('  %-18s n %2d  release in the label: singer %3.0f ms, ours %3.0f (plan %3.0f); ours - singer %+4.0f ms (|.| %2.0f, within 10 ms: %2d)' % (
            name, len(g), 1000 * med([r['rel_m'] for r in g]), 1000 * med([r['rel_o'] for r in g]), 1000 * med([r['rel_plan'] for r in g]), np.median(d), np.median(np.abs(d)), int((np.abs(d) <= 10).sum())))
        print('  %-18s breath ours - singer, 0.3-3 / 3-8 kHz: on the singer\'s release %+5.1f / %+5.1f | each on its own %+5.1f / %+5.1f | burst %+5.1f | VOT singer %2.0f ms (voiced within 150 ms: %2d), ours %2.0f (%2d)' % (
            '', med([r['o_lo_s'] - r['m_lo_s'] for r in g]), med([r['o_hi_s'] - r['m_hi_s'] for r in g]), med([r['o_lo_own'] - r['m_lo_own'] for r in g]), med([r['o_hi_own'] - r['m_hi_own'] for r in g]),
            med([r['o_burst'] - r['m_burst'] for r in g]), 1000 * med([r['vot_m'] for r in g]), sum(r['vot_m'] is not None for r in g), 1000 * med([r['vot_o'] for r in g]), sum(r['vot_o'] is not None for r in g)))
        print('  %-18s levels re the vowels, each on its own release: singer %5.1f / %5.1f, ours %5.1f / %5.1f' % ('', med([r['m_lo_own'] for r in g]), med([r['m_hi_own'] for r in g]), med([r['o_lo_own'] for r in g]), med([r['o_hi_own'] for r in g])))




def rel_alt(S, a, b):
    """two other release detectors on the same 2-8 kHz track: (B) stage 1's rule, the first frame 15 dB above the label's
    lowest level AFTER that lowest point; (C) the largest rise over 6 ms inside the label"""
    br = S.band(2000, 8000); m = (S.t >= a) & (S.t < b + 0.005)
    t = S.t[m]; L = 10 * np.log10(np.convolve(br[m], np.ones(3) / 3, 'same') + 1e-30)
    k0 = int(np.argmin(L)); up = np.nonzero(L[k0:] >= L[k0] + 15)[0]
    tb = float(t[k0 + up[0]]) if len(up) else float(t[k0 + int(np.argmax(L[k0:]))])
    d = L[3:] - L[:-3]; tc = float(t[int(np.argmax(d)) + 3]) if len(d) else b
    return tb, tc


def detectors(tag):
    """validate the release detector on the singers: three rules on the same tokens"""
    R = []
    for f, i in bench.FULL:
        fn = bench.fn_of(f, i, tag); J, seg = Y.load(fn)
        sm, xm = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (f, i))); M = Y.Sig(xm, sm, seg); Tm = Y.pitch_track(xm, sm)
        so, xo = HB.read_wav(os.path.join(HB.REN, fn + '.wav')); O = Y.Sig(xo, so, seg)
        for k, (a, b, p) in enumerate(seg):
            if p not in PTK + ('b', 'd', 'g') or b - a < 0.03: continue
            ta = Y.release_time(M, a, b); tb, tc = rel_alt(M, a, b); oa = Y.release_time(O, a, b); ob, oc = rel_alt(O, a, b)
            t, fq = Tm; mv = (t >= a) & (t < b + 0.1) & (fq > 0); 
            R.append(dict(p=p, fit=f.split('_')[2] in bench.FIT_SONGS, dur=b - a, A=ta - a, B=tb - a, C=tc - a, oA=oa - a, oB=ob - a, oC=oc - a, plan=HB.REL_FRAC[p.upper()] * (b - a)))
    json.dump(R, open(os.path.join(OUT, 'detectors_%s.json' % tag), 'w'), indent=1)
    print('the singers\' release inside the label by three detectors (A yardsticks.release_time, B 15 dB above the label\'s minimum after it, C the largest 6 ms rise)')
    for p in ('p', 't', 'k', 'b', 'd', 'g'):
        g = [r for r in R if r['p'] == p]
        if not g: continue
        fr = lambda key: np.median([r[key] / r['dur'] for r in g])
        ag = lambda x, y: int(sum(abs(r[x] - r[y]) <= 0.010 for r in g))
        print('  %s n %2d  fraction A %.2f B %.2f C %.2f (REL_FRAC %.2f) | agree within 10 ms: A-B %2d, A-C %2d, B-C %2d | ms before the label end: A %3.0f B %3.0f C %3.0f (IQR of C %3.0f-%3.0f) | ours: A %.2f B %.2f C %.2f' % (
            p, len(g), fr('A'), fr('B'), fr('C'), HB.REL_FRAC[p.upper()], ag('A', 'B'), ag('A', 'C'), ag('B', 'C'),
            *[1000 * np.median([r['dur'] - r[k] for r in g]) for k in 'ABC'], *[1000 * v for v in np.percentile([r['dur'] - r['C'] for r in g], [25, 75])], fr('oA'), fr('oB'), fr('oC')))


def inside(n=10):
    """the body's own state through every h and after every p t k release of the first n phrases holding both kinds:
    glottal flow (cm3/s), glottal opening (cm2), the narrowest oral area, and the aspiration source's size
    (Re^2 - 1200^2, the amplitude law) -- per window, medians"""
    import score as SC, v2
    cps = v2.CPS; H, K = [], []
    done = 0
    for name, idx in bench.FULL:
        t0, t1, seg = HB.phrases(name)[idx]
        if not any(p == 'hh' for a, b, p in seg) and done >= n // 2: continue
        if done >= n: break
        done += 1
        sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
        f_man = HB.pitch_track(x, sr, t0, t1, cps, hi=HB.f0_hi(name)); i0 = int(HB.LEAD * cps)
        real = SC.timeline; SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg)
        try: art = SC.build([], cps, pitch=((i0 + np.arange(len(f_man))) / cps, f_man))
        finally: SC.timeline = real
        nf = len(art['lens']); f0 = np.full(nf, f_man[0]); m = min(len(f_man), nf - i0); f0[i0:i0 + m] = f_man[:m]; f0[i0 + m:] = f_man[m - 1]
        areas = np.asarray(art['aopen'], float); N = int(nf / cps * v2.FS)
        hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
        Pl = SC.breath(f0, cps, N)
        y, ug, ag = v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']),
                             SC.pitch_command(f0, areas, art['lens'], cps), Pl, teeth=art['teeth'], holds=hv)
        amin = areas[:, 1:].min(1)
        def st(a, b):
            u = np.abs(ug[int(a * v2.FS):int(b * v2.FS)]); g = ag[int(a * v2.FS):int(b * v2.FS)]
            if len(u) < 8: return None
            w = int(0.004 * v2.FS); us = np.convolve(u, np.ones(w) / w, 'same')
            Re = v2.RHO * us / (v2.MU * v2.LG * v2.FOLD_L)
            return dict(U=float(np.median(us)), Ag=float(np.median(g)), Ao=float(np.median(amin[int(a * cps):max(int(a * cps) + 1, int(b * cps))])),
                        src=float(np.sqrt(np.mean(np.maximum(Re * Re - 1200.0 ** 2, 0.0) ** 2))), Pl=float(np.mean(Pl[int(a * v2.FS):int(b * v2.FS)]) / v2.CMH2O))
        off = HB.LEAD - seg[0][0]
        V = [st(a + off + 0.02, b + off - 0.02) for a, b, p in seg if p in HB.VOWELS and b - a > 0.08]
        vref = np.median([v['U'] for v in V if v])
        for a, b, p in seg:
            a += off; b += off
            if p == 'hh' and b - a >= 0.03:
                d = b - a; r = st(a + 0.25 * d, b - 0.25 * d)
                if r: H.append(dict(r, p=p, vU=vref))
            if p in PTK and b - a >= 0.03:
                tr = a + HB.REL_FRAC[p.upper()] * (b - a)
                r = dict(p=p, vU=vref)
                for nm, (u, w) in (('hold', (-0.03, -0.005)), ('r0', (0.0, 0.01)), ('r1', (0.01, 0.04)), ('r2', (0.04, 0.07))):
                    q = st(tr + u, tr + w)
                    if q: r[nm] = q
                K.append(r)
        print('.', end='', flush=True)
    print()
    json.dump(dict(h=H, ptk=K), open(os.path.join(OUT, 'inside.json'), 'w'), indent=1)
    md = lambda g, k: np.median([r[k] for r in g])
    print('our body, V2_ASP %.0f; medians. flow cm3/s | glottal opening cm2 | narrowest oral area cm2 | source size (Re^2 - 1200^2, rms; dB re h) | lungs cmH2O' % v2.ASPG)
    h0 = md(H, 'src')
    print('  h, middle half           n %2d  %4.0f | %.2f | %.2f | %.2e (  0.0 dB) | %.1f   (the phrases\' vowels: %3.0f cm3/s)' % (len(H), md(H, 'U'), md(H, 'Ag'), md(H, 'Ao'), h0, md(H, 'Pl'), md(H, 'vU')))
    for grp in ('ptk', 'p', 't', 'k'):
        for nm, lab in (('hold', 'hold, 30-5 ms before'), ('r0', '0-10 ms after release'), ('r1', '10-40 ms after'), ('r2', '40-70 ms after')):
            g = [r[nm] for r in K if nm in r and r['p'] in grp]
            if not g: continue
            print('  %-3s %-21s n %2d  %4.0f | %.2f | %.2f | %.2e (%+5.1f dB) | %.1f' % (grp, lab, len(g), md(g, 'U'), md(g, 'Ag'), md(g, 'Ao'), md(g, 'src'), 20 * np.log10(md(g, 'src') / h0 + 1e-12), md(g, 'Pl')))


def glot(settings, n=8):
    """the glottis after a voiceless stop's release: for each (GL_PEAK, GL_READD) the flow, the opening, the source size
    10-40 ms after the plan's release, the breath in the sound there (0.3-3 / 3-8 kHz re the phrase's vowels) and the voice
    onset time, on the n phrases richest in p t k. In memory (score's two numbers set on the loaded module)."""
    import score as SC, v2
    cps = v2.CPS
    cnt = lambda f, i: sum(p in PTK and b - a >= 0.03 for a, b, p in HB.phrases(f)[i][2])
    pick = sorted(bench.FULL, key=lambda fi: -cnt(*fi))[:n]
    keep = (SC.GL_PEAK, SC.GL_READD); out = {}
    for pk, rd in settings:
        SC.GL_PEAK, SC.GL_READD = pk, rd; K = []
        for name, idx in pick:
            t0, t1, seg = HB.phrases(name)[idx]
            sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
            f_man = HB.pitch_track(x, sr, t0, t1, cps, hi=HB.f0_hi(name)); i0 = int(HB.LEAD * cps)
            real = SC.timeline; SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg)
            try: art = SC.build([], cps, pitch=((i0 + np.arange(len(f_man))) / cps, f_man))
            finally: SC.timeline = real
            nf = len(art['lens']); f0 = np.full(nf, f_man[0]); m = min(len(f_man), nf - i0); f0[i0:i0 + m] = f_man[:m]; f0[i0 + m:] = f_man[m - 1]
            areas = np.asarray(art['aopen'], float); N = int(nf / cps * v2.FS)
            hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
            y, ug, ag = v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']),
                                 SC.pitch_command(f0, areas, art['lens'], cps), SC.breath(f0, cps, N), teeth=art['teeth'], holds=hv)
            off = HB.LEAD - seg[0][0]; sg = [(a + off, b + off, p) for a, b, p in seg]
            S = Y.Sig(np.asarray(y, float), 44100, sg); T = Y.pitch_track(np.asarray(y, float), 44100)
            for a, b, p in sg:
                if p not in PTK or b - a < 0.03: continue
                tr = a + HB.REL_FRAC[p.upper()] * (b - a)
                u = np.abs(ug[int((tr + 0.01) * v2.FS):int((tr + 0.04) * v2.FS)]); w = int(0.004 * v2.FS); us = np.convolve(u, np.ones(w) / w, 'same')
                Re = v2.RHO * us / (v2.MU * v2.LG * v2.FOLD_L)
                K.append(dict(p=p, U=float(np.median(us)), Upk=float(np.abs(ug[int(tr * v2.FS):int((tr + 0.07) * v2.FS)]).max()),
                              Ag=float(np.median(ag[int((tr + 0.01) * v2.FS):int((tr + 0.04) * v2.FS)])),
                              src=float(np.sqrt(np.mean(np.maximum(Re * Re - 1200.0 ** 2, 0.0) ** 2))),
                              lo=S.db(S.band(300, 3000), tr + 0.01, tr + 0.04), hi=S.db(S.band(3000, 8000), tr + 0.01, tr + 0.04), vot=vot(T, tr, b)))
            print('.', end='', flush=True)
        md = lambda k: float(np.median([r[k] for r in K if r[k] is not None]))
        out['%g_%g' % (pk, rd)] = K
        print('\n  peak %2.0f ms before the release, re-adduction %3.0f ms: n %2d  flow %3.0f cm3/s (peak %4.0f) | opening %.2f cm2 | source %+5.1f dB re our h | breath 0.3-3 / 3-8 kHz %5.1f / %5.1f dB re the vowels (the men -23.1 / -25.1) | VOT %2.0f ms (the men 56)' % (
            1000 * pk, 1000 * rd, len(K), md('U'), md('Upk'), md('Ag'), 20 * np.log10(md('src') / 7.81e6 + 1e-12), md('lo'), md('hi'), 1000 * md('vot')))
    SC.GL_PEAK, SC.GL_READD = keep
    json.dump(out, open(os.path.join(OUT, 'glot.json'), 'w'))


if __name__ == '__main__' and sys.argv[1] == 'detectors': detectors(sys.argv[2])
if __name__ == '__main__' and sys.argv[1] == 'glot': glot([tuple(float(v) for v in a.split(':')) for a in sys.argv[2:]])
if __name__ == '__main__' and sys.argv[1] == 'inside': inside(int(sys.argv[2]) if len(sys.argv) > 2 else 10)
if __name__ == '__main__' and sys.argv[1] == 'align': align(sys.argv[2], '--women' in sys.argv)


def hvoice(tag, women=False):
    """is the singers' h voiced? per h label >= 30 ms: Praat's voiced share (2 ms steps), the 0.1-1 kHz and 0.3-3 kHz
    level in its middle half re the file's vowels, and the same for ours"""
    import parselmouth
    R = []
    for f, i in (bench.FULL_W if women else bench.FULL):
        fn = bench.fn_of(f, i, tag)
        if not os.path.exists(os.path.join(HB.REN, fn + '.wav')): continue
        J, seg = Y.load(fn)
        if not any(p == 'hh' for a, b, p in seg): continue
        r = {}
        for w, path in (('o', fn), ('m', 'hb_%s_p%02d_man' % (f, i))):
            sr, x = HB.read_wav(os.path.join(HB.REN, path + '.wav')); S = Y.Sig(x, sr, seg)
            pt = parselmouth.Sound(np.asarray(x, float), sr).to_pitch(time_step=0.002, pitch_floor=70, pitch_ceiling=900 if women else 500)
            r[w] = (S, pt.xs(), pt.selected_array['frequency'])
        for k, (a, b, p) in enumerate(seg):
            if p != 'hh' or b - a < 0.03: continue
            d = b - a; q = dict(dur=d, between=(k > 0 and seg[k - 1][2] in HB.VOWELS and k + 1 < len(seg) and seg[k + 1][2] in HB.VOWELS), first=k == 0)
            for w in ('o', 'm'):
                S, tp, fp = r[w]; m = (tp >= a) & (tp < b)
                q[w] = dict(share=float(np.mean(fp[m] > 0)) if m.any() else 0.0, lf=S.db(S.band(100, 1000), a + 0.25 * d, b - 0.25 * d),
                            lo=S.db(S.band(300, 3000), a + 0.25 * d, b - 0.25 * d), hi=S.db(S.band(3000, 8000), a + 0.25 * d, b - 0.25 * d))
            R.append(q)
    json.dump(R, open(os.path.join(OUT, 'hvoice_%s%s.json' % (tag, '_women' if women else '')), 'w'), indent=1)
    print('%s: h labels >= 30 ms. voiced share (labels voiced > 50 %%) | 0.1-1 / 0.3-3 / 3-8 kHz in the middle half, dB re the vowels (median)' % tag)
    for name, sel in (('all', lambda q: True), ('between vowels', lambda q: q['between']), ('phrase-initial', lambda q: q['first']), ('other', lambda q: not q['between'] and not q['first'])):
        g = [q for q in R if sel(q)]
        if not g: continue
        for w, lab in (('m', 'singer'), ('o', 'ours')):
            sh = np.array([q[w]['share'] for q in g])
            print('  %-15s %-6s n %2d  share %.2f (%2d) | %6.1f / %6.1f / %6.1f' % (name, lab, len(g), sh.mean(), int((sh > 0.5).sum()), *[np.median([q[w][k] for q in g]) for k in ('lf', 'lo', 'hi')]))


if __name__ == '__main__' and sys.argv[1] == 'hvoice': hvoice(sys.argv[2], '--women' in sys.argv)


def _cls(p):
    if p in HB.VOWELS: return 'vowel'
    if p in PTK: return 'p t k'
    if p in ('b', 'd', 'g'): return 'b d g'
    if p == 'hh': return 'h'
    if p in ('s', 'f', 'sh', 'th', 'ch'): return 'voiceless fricative'
    if p in ('m', 'n', 'ng'): return 'nasal'
    if p in ('w', 'y', 'l', 'r'): return 'glide / liquid'
    return 'voiced fricative'


def onsets(tag, women=False):
    """the start of every phrase: 0.1-5 kHz re the file's vowels at 200-100 and 100-20 ms before the first label and in its
    first 40 ms, ours and the singer, by the first phone's class; and the h labels by fifths (0.3-3 kHz), phrase-initial / later"""
    R, H = {}, []
    for f, i in (bench.FULL_W if women else bench.FULL):
        fn = bench.fn_of(f, i, tag)
        if not os.path.exists(os.path.join(HB.REN, fn + '.wav')): continue
        J, seg = Y.load(fn); a, b, p = seg[0]; q = {}; S = {}
        for w, path in (('o', fn), ('m', 'hb_%s_p%02d_man' % (f, i))):
            sr, x = HB.read_wav(os.path.join(HB.REN, path + '.wav')); S[w] = Y.Sig(x, sr, seg); br = S[w].band(100, 5000)
            q[w] = [S[w].db(br, a - 0.20, a - 0.10), S[w].db(br, a - 0.10, a - 0.02), S[w].db(br, a, a + 0.04)]
        R.setdefault(_cls(p), []).append(q)
        for k, (a, b, p) in enumerate(seg):
            if p == 'hh' and b - a >= 0.03:
                e = np.linspace(a, b, 6)
                H.append(dict(first=k == 0, dur=b - a, **{w: [S[w].db(S[w].band(300, 3000), u, v) for u, v in zip(e[:-1], e[1:])] for w in 'om'}))
    json.dump(dict(first={c: g for c, g in R.items()}, h=H), open(os.path.join(OUT, 'onsets_%s%s.json' % (tag, '_women' if women else '')), 'w'))
    print('%s: 0.1-5 kHz dB re the vowels at 200-100 / 100-20 ms before the first label / in its first 40 ms' % tag)
    for c, g in sorted(R.items(), key=lambda kv: -len(kv[1])):
        md = lambda w, j: np.median([q[w][j] for q in g])
        print('  %-20s n %2d  singer %5.0f %5.0f %5.0f    ours %5.0f %5.0f %5.0f' % (c, len(g), md('m', 0), md('m', 1), md('m', 2), md('o', 0), md('o', 1), md('o', 2)))
    for name, sel in (('h, phrase-initial', lambda r: r['first']), ('h, later', lambda r: not r['first'])):
        g = [r for r in H if sel(r)]
        if g: print('  %-18s n %2d  0.3-3 kHz by fifths of the label: singer %s | ours %s' % (name, len(g), ' '.join('%4.0f' % v for v in np.median([r['m'] for r in g], 0)), ' '.join('%4.0f' % v for v in np.median([r['o'] for r in g], 0))))


def firsts(A, B):
    """each phrase's first phone and first vowel: its distance to the singer in row B minus row A (stored tables)"""
    TA = json.load(open(os.path.join(bench.RUNS, A, 'table.json'))); TB = json.load(open(os.path.join(bench.RUNS, B, 'table.json')))
    seen, d1, dv, sv = set(), [], [], set()
    for a, b in zip(TA, TB):
        assert a['ph'] == b['ph']
        k = b['fn']
        if k not in seen: seen.add(k); d1.append(b['ours_man1'] - a['ours_man1'])
        if k not in sv and b['ph'] in HB.VOWELS: sv.add(k); dv.append(b['ours_man1'] - a['ours_man1'])
    for name, d in (('first phone', d1), ('first vowel', dv)):
        d = np.array(d); print('  %s -> %s, each phrase\'s %s: n %d, paired mean %+.3f +- %.3f dB, worse by > 1 dB: %d, better by > 1 dB: %d' % (A, B, name, len(d), d.mean(), d.std() / np.sqrt(len(d)), int((d > 1).sum()), int((d < -1).sum())))


if __name__ == '__main__' and sys.argv[1] == 'onsets': onsets(sys.argv[2], '--women' in sys.argv)
if __name__ == '__main__' and sys.argv[1] == 'firsts': firsts(sys.argv[2], sys.argv[3])
