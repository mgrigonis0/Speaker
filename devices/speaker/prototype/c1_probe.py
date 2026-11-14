"""c1 (plan revision 11, decision 3): the sudden cuts (> 20 dB in 6 ms, s5_probe's detector) -- what each one is. Measuring only.

    python3 c1_probe.py run <tag> [--women] [--max N]
For every phrase of the row: the cuts of ours and of the singer (s5_probe.events), each with its place (the phone under
it, the next phone or the phrase's end); the same count on ours through the recordings' measured room tail (room.tail,
cause a); then, for the phrases with a cut, the phrase rendered again in memory (the row's settings, the bench's own
render path) to read the body at each cut: the glottis' mean opening over the 40 ms before (cause b: does it open before a
voiceless closure?), its vibration amplitude over 10 ms before / after, the mean flow 0-10 ms after, and the tract's
narrowest area at the cut and 6 ms after (cause c: did the voice run into a closure?) -> runs/c1/<tag>.json
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, yardsticks as Y, s5_probe as S5, room, v2

OUT = os.path.join(bench.RUNS, 'c1'); os.makedirs(OUT, exist_ok=True)
VOICELESS = ('p', 't', 'k', 'f', 'th', 's', 'sh', 'hh', 'ch')


def sig(x, sr, seg):
    S = Y.Sig(x, sr, seg); br = S.band(100, 5000)
    S.ref = np.median([np.mean(br[(S.t >= a) & (S.t < b)]) for a, b, p in seg if p in HB.VOWELS]); return S


def place(seg, t):
    for j, (a, b, p) in enumerate(seg):
        if a - 0.005 <= t < b + 0.005:
            return p, (seg[j + 1][2] if j + 1 < len(seg) else 'END'), float(b - t)
    return '-', '-', 0.0


def inside(name, idx, tag):
    """render the phrase again (the bench's path, settings from the environment) and keep the last synth's state"""
    got = {}
    real_synth, real_save, real_build = v2.synth, v2.save, None
    import score as SC
    real_build = SC.build
    def synth(areas, lens, *a, **k):
        y, ug, ag = real_synth(areas, lens, *a, **k); got.update(areas=np.asarray(areas), ug=ug, ag=ag, y=y); return y, ug, ag
    v2.synth = synth; v2.save = lambda y, name: None
    try:
        HB.render(name, idx, 'c1tmp')
    finally:
        v2.synth, v2.save = real_synth, real_save
    return got


def run(tag, women=False, nmax=None):
    R = dict(singer=[], ours=[], room=[]); rows = []
    for f, i in (bench.FULL_W if women else bench.FULL):
        fn = bench.fn_of(f, i, tag)
        if not os.path.exists(os.path.join(HB.REN, fn + '.wav')): continue
        J, seg = Y.load(fn)
        sr, x = HB.read_wav(os.path.join(HB.REN, fn + '.wav'))
        srm, xm = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (f, i)))
        xr = room.tail(x, sr)
        cu = {k: S5.events(sig(xx, s, seg))[1] for k, xx, s in (('ours', x, sr), ('singer', xm, srm), ('room', xr, sr))}
        for k in cu: R[k] += [(f, i, t) for t, _ in cu[k]]
        if cu['ours']: rows.append((f, i, seg, cu['ours'], J))
    print('%s: cuts in %d phrases: singer %d | ours %d | ours through the room tail %d' % (tag, len(rows), len(R['singer']), len(R['ours']), len(R['room'])))
    out = []
    for n_, (f, i, seg, cuts, J) in enumerate(rows):
        if nmax and n_ >= nmax: break
        g = inside(f, i, tag)
        FS = v2.FS; A = g['areas']; cps = v2.CPS
        sr_, x_ = HB.read_wav(os.path.join(HB.REN, bench.fn_of(f, i, tag) + '.wav'))
        yy = np.asarray(g['y'], float); m_ = min(len(yy), len(x_))
        same = float(np.corrcoef(yy[:m_], x_[:m_])[0, 1])          # the render in memory must be the row's own
        off = J['off']
        for t, size in cuts:
            p, nxt, left = place(seg, t)
            s = int(t * FS)
            w = lambda a, b: slice(max(0, s + int(a * FS)), max(1, s + int(b * FS)))
            ag, ug = g['ag'], g['ug']
            amp = lambda a, b: float(np.percentile(ag[w(a, b)], 95) - np.percentile(ag[w(a, b)], 5))
            fr = lambda d: min(len(A) - 1, int((t + d) * cps))
            out.append(dict(f=f, i=i, t=t, size=size, ph=p, nxt=nxt, left_ms=1000 * left,
                            glot_mean_40=float(np.mean(ag[w(-0.04, 0)])), glot_mean_at=float(np.mean(ag[w(-0.003, 0.003)])),
                            vib_before=amp(-0.012, -0.002), vib_after=amp(0.002, 0.012),
                            flow_after=float(np.mean(ug[w(0, 0.01)])), flow_before=float(np.mean(ug[w(-0.012, -0.002)])),
                            tract_min_at=float(A[fr(0)].min()), tract_min_6=float(A[fr(0.006)].min())))
        print('  %s p%02d: %d cut(s); render in memory vs the row: r = %.5f' % (f, i, len(cuts), same), flush=True)
    json.dump(dict(counts={k: len(v) for k, v in R.items()}, cuts=out), open(os.path.join(OUT, '%s%s.json' % (tag, '_women' if women else '')), 'w'))
    summary(out)


def summary(out):
    cls = lambda r: ('vowel' if r['ph'] in HB.VOWELS else r['ph'])
    n = len(out)
    if not n: return
    ve = [r for r in out if r['ph'] in HB.VOWELS]
    into = lambda r: 'end' if r['nxt'] == 'END' else ('voiceless' if r['nxt'] in VOICELESS else 'voiced')
    print('read %d cuts: under a vowel %d (into voiceless %d, phrase end %d, voiced %d); elsewhere %d' % (
        n, len(ve), sum(into(r) == 'voiceless' for r in ve), sum(into(r) == 'end' for r in ve), sum(into(r) == 'voiced' for r in ve), n - len(ve)))
    for name, sel in (('vowel -> voiceless / end', lambda r: r['ph'] in HB.VOWELS and into(r) != 'voiced'), ('vowel -> voiced', lambda r: r['ph'] in HB.VOWELS and into(r) == 'voiced'), ('elsewhere', lambda r: r['ph'] not in HB.VOWELS)):
        g = [r for r in out if sel(r)]
        if not g: continue
        md = lambda k: np.median([r[k] for r in g])
        print('  %-26s n %2d  ms before the label end %4.0f | glottis mean 40 ms before %.3f, at the cut %.3f cm2 | vibration %.3f -> %.3f cm2 | '
              'flow %4.0f -> %4.0f cm3/s | tract min at / +6 ms %.3f / %.3f cm2 | adducted at the cut (<= 0.05): %d'
              % (name, len(g), md('left_ms'), md('glot_mean_40'), md('glot_mean_at'), md('vib_before'), md('vib_after'), md('flow_before'), md('flow_after'),
                 md('tract_min_at'), md('tract_min_6'), sum(r['glot_mean_at'] <= 0.05 for r in g)))


if __name__ == '__main__':
    if sys.argv[1] == 'run':
        a = [x for x in sys.argv[2:] if not x.startswith('--')]
        nm = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else None
        run(a[0], '--women' in sys.argv, nm)
    if sys.argv[1] == 'read':
        summary(json.load(open(os.path.join(OUT, sys.argv[2] + '.json')))['cuts'])
