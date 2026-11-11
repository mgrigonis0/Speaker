"""S2 probe after 3b-2 (plan revision 5): why the breath rule moved the stop edges, and what a second ear pass gives.

    python3 s2_probe.py [fast|full] [rows ...]     rows: A const 5.7 | B rule as coded in b2 | C = B + guard on the envelope
                                                         D rule rising only above the reference note + guard on the envelope
Per row and number of ear passes (0-2): vowels failing (> 50 cents or silent, b2_eval's measure) and the stop edges
(stop_edges' four numbers, ours - man, |.| summed per stop). Renders in memory; nothing is written but s2_probe.json.
"""
import os, sys, json, inspect
import numpy as np
import cfg  # noqa: F401
import v2, score as SC, human_bench as HB, bench, yardsticks as Y, pitch_eval as PE, stop_edges as SE
from scipy.signal import butter, sosfiltfilt
from concurrent.futures import ProcessPoolExecutor

# the expansion guard of v2.synth made swappable (same code otherwise)
_OLD = "env[min(int(a_ * FS), N - 1)] >= 0.9 * emax"     # v2.synth's guard since revision 5 (before: Pl against its max)
_src = inspect.getsource(v2.synth); assert _OLD in _src
exec(compile(_src.replace(_OLD, "GUARD(Pl, a_)"), 'v2_synth_probe', 'exec'), v2.__dict__)
OLD_GUARD = lambda Pl, a_: Pl[min(int(a_ * v2.FS), len(Pl) - 1)] >= 0.9 * np.max(Pl)

def breath_floor(f0_frames, cps):          # score.breath_frames with the rise only above the reference note, cap 15
    f = np.asarray(f0_frames, float).copy(); ok = f > 0; f = np.interp(np.arange(len(f)), np.nonzero(ok)[0], f[ok])
    lf = np.log2(f); k = max(1, int(SC.BREATH_TAU * cps)); pad = np.r_[np.full(k, lf[0]), lf, np.full(k, lf[-1])]
    lf = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]
    return np.minimum(15.0, 5.7 * 2.0 ** (SC.BREATH_S * np.maximum(0.0, lf - np.log2(SC.F_REF / v2.FOLD_L))))

def breath_b2(f0_frames, cps):             # the rule as coded in b2 (no floor, no cap): rows B, C (score has the floor since revision 5)
    f = np.asarray(f0_frames, float).copy(); ok = f > 0; f = np.interp(np.arange(len(f)), np.nonzero(ok)[0], f[ok])
    lf = np.log2(f); k = max(1, int(SC.BREATH_TAU * cps)); pad = np.r_[np.full(k, lf[0]), lf, np.full(k, lf[-1])]
    lf = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]
    return 5.7 * 2.0 ** (SC.BREATH_S * (lf - np.log2(SC.F_REF / v2.FOLD_L)))

def edges(x, sr, seg):                     # stop_edges.measure on an array
    x = x / (np.abs(x).max() + 1e-12)
    e = lambda lo, hi: sosfiltfilt(butter(4, [lo, hi], 'band', fs=sr, output='sos'), x) ** 2
    hf, lf = e(3000, 8000), e(100, 5000)
    vv = np.median([np.mean(lf[int(a * sr):int(b * sr)]) for a, b, p in seg if p in HB.VOWELS])
    db = lambda s, a, b: max(-60.0, 10 * np.log10(np.mean(s[max(0, int(a * sr)):int(b * sr)]) / vv + 1e-12))
    return {i: (db(hf, a, a + 0.015), db(hf, a + 0.015, b - 0.015), db(hf, b - 0.015, b + 0.015), db(lf, a + 0.015, b - 0.015))
            for i, (a, b, p) in enumerate(seg) if p in SE.STOPS and b - a >= 0.04}

def one(arg):
    name, idx, rows = arg
    import parselmouth
    SC.PITCHMAP = True; real_bf = SC.breath_frames
    t0, t1, seg0 = HB.phrases(name)[idx]; tl = SC.timeline
    SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg0)
    try: art = SC.build([], v2.CPS)
    finally: SC.timeline = tl
    cps = v2.CPS; nf = len(art['lens']); N = int(nf / cps * v2.FS); fr = np.arange(nf)
    sr, x = HB.read_wav(os.path.join(HB.NUS_WAV, name + '.wav'))
    fm = HB.pitch_track(x, sr, t0, t1, cps, hi=HB.f0_hi(name))
    f0 = np.full(nf, fm[0]); i0 = int(HB.LEAD * cps); n = min(len(fm), nf - i0); f0[i0:i0 + n] = fm[:n]; f0[i0 + n:] = fm[n - 1]
    man = np.concatenate([np.zeros(int(max(0.0, HB.LEAD - t0) * sr)), x[int(max(0.0, t0 - HB.LEAD) * sr):int((t1 + 0.25) * sr)]])
    off = HB.LEAD - seg0[0][0]; seg = [(a + off, b + off, p) for a, b, p in seg0]
    Tm = PE.tr(man.astype(float), sr, 500); Em = edges(man, sr, seg)
    areas = np.asarray(art['aopen'], float); env = v2.lung(N, 1.0) / v2.CMH2O
    hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
    out = dict(name=name, idx=idx, rows={})
    for row in rows:
        SC.BREATH_P = 0.0 if row == 'A' else 5.7; SC.breath_frames = breath_floor if row == 'D' else breath_b2 if row in 'BC' else real_bf
        v2.GUARD = (lambda Pl, a_: env[min(int(a_ * v2.FS), N - 1)] >= 0.9) if row in 'CD' else OLD_GUARD
        Pl = SC.breath(f0, cps, N) if SC.BREATH_P > 0 else v2.lung(N, 5.7)
        go = lambda f: v2.synth(areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f, Pl, teeth=art['teeth'], holds=hv)[0]
        cmd = SC.pitch_command(f0, areas, art['lens'], cps); y = go(cmd)
        for npass in (0, 1, 2):
            if npass:                      # the ear's pass exactly as human_bench.render does it
                p = parselmouth.Sound(np.asarray(y, float), 44100).to_pitch(time_step=1.0 / cps, pitch_floor=70, pitch_ceiling=HB.f0_hi(name))
                fo = np.interp(fr / cps, p.xs(), p.selected_array['frequency'])
                r = np.where((fo > 0) & (fr >= i0) & (fr < i0 + n), f0 / np.maximum(fo, 1), np.nan); ok = ~np.isnan(r)
                if ok.sum() > 5:
                    r = np.interp(fr, np.nonzero(ok)[0], r[ok]); r = np.convolve(r, np.ones(5) / 5, 'same')
                    cmd = cmd * np.clip(r, 0.8, 1.25); y = go(cmd)
            D = Y.pitch_diff(seg, PE.tr(np.asarray(y, float), 44100, 500), Tm); Eo = edges(np.asarray(y, float), 44100, seg); V = []
            for k, (a, b, p) in enumerate(seg):
                if p not in HB.VOWELS or b - a < 0.08: continue
                t, f = Tm; m = (t >= a + 0.2 * (b - a)) & (t < b - 0.2 * (b - a))
                if int(np.sum(f[m] > 0)) < 4: continue
                c = D.get(('pitch', k)); V.append((float(np.median(f[(t >= a) & (t < b) & (f > 0)])), None if c is None else c['cents']))
            out['rows']['%s%d' % (row, npass)] = dict(v=V, s=[(seg[k][2], list(Eo[k]), list(Em[k])) for k in Eo if k in Em])
    SC.breath_frames = real_bf
    return out

def table(R):
    for key in sorted(R[0]['rows']):
        V = [v for r in R for v in r['rows'][key]['v']]; c = np.abs([v[1] for v in V if v[1] is not None]); sil = sum(v[1] is None for v in V)
        line = '%s  vowels %3d  failing %4.1f %% (silent %d)  p90 %5.1f |' % (key, len(V), 100 * (np.sum(c > 50) + sil) / len(V), sil, np.percentile(c, 90))
        for grp in ('fit', 'test'):
            tot = []
            for p in SE.STOPS:
                Q = [s for r in R if (r['name'].split('_')[2] in bench.FIT_SONGS) == (grp == 'fit') for s in r['rows'][key]['s'] if s[0] == p]
                if Q: tot.append((len(Q), float(np.sum(np.abs(np.median(np.array([s[1] for s in Q]) - np.array([s[2] for s in Q]), 0))))))
            if tot: line += '  stop edges %s %.1f' % (grp, sum(a * b for a, b in tot) / sum(a for a, b in tot))
        print(line)

if __name__ == '__main__':
    a = sys.argv[1:]; ph = bench.FULL if 'full' in a else bench.FAST; rows = [r for r in a if r in list('ABCD')] or ['A', 'D']
    with ProcessPoolExecutor(2) as ex:
        R = list(ex.map(one, [(f, i, rows) for f, i in ph]))
    json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 's2_probe.json'), 'w')); table(R)
