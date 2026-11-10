"""Known damage on the men's own recordings (plan-2026-11-11 revision 1, step 1a): does each feature see the fault it is for?

    python3 yardsticks_valid.py [fast|full]     -> ../research/runs/y1/valid.json and a table

Each damage is applied to the man's own phrase (the bench cut, his labels); the damaged file is measured against the clean
one with the yardsticks' features and the men's p75 (runs/y1/tol.json). Pass per targeted feature: >= 80 % of touched
tokens beyond the men, <= 30 % of untouched tokens of the same family (spill-over). Sizes are about our median gap in y1
(closing +14 dB; hold voicing -16 dB; fricative level -10 dB) or the named fault itself (a click, a missing burst).
"""
import os, sys, json
import numpy as np
import yardsticks as Y, human_bench as HB, bench
from scipy.signal import butter, sosfiltfilt

TL = json.load(open(os.path.join(Y.OUT, 'tol.json')))
RNG = np.random.default_rng(0)
CENTS = 75.0     # pitch damage: between the flag (50) and our p90 error (93 cents, brief §2); hand-picked within that range


def filt(x, sr, kind, f):
    return sosfiltfilt(butter(4, f, kind, fs=sr, output='sos'), x)


def idx(sr, a, b, n):
    return max(0, int(a * sr)), min(n, int(b * sr))


def damages(x, sr, seg, S):
    """-> {name: (damaged signal, touched token indices or None for the whole file, [(family, feature) targeted])}"""
    n = len(x); out = {}
    lfw = filt(x, sr, 'low', 5000); vref = np.median([np.mean(lfw[int(a * sr):int(b * sr)] ** 2) for a, b, p in seg
                                                       if p in HB.VOWELS and b - a > 0.02])     # vowels' waveform power
    stops = [i for i, (a, b, p) in enumerate(seg) if Y.FAM.get(p) == 'stop' and b - a >= 0.03]
    rel = {i: Y.release_time(S, seg[i][0], seg[i][1]) for i in stops}
    # 1 click: 1 ms of noise at every consonant onset
    y = x.copy(); t = []
    for i, (a, b, p) in enumerate(seg):
        if p not in HB.VOWELS and b - a >= 0.03:
            k = int(a * sr); y[k:k + int(0.001 * sr)] += 0.5 * RNG.standard_normal(int(0.001 * sr)); t.append(i)
    out['click'] = (y, t, [('cut', 'crest')])
    # 1b cut (added 2026-11-11, the ear's "cuts"; not in revision 1's list): 10 ms of silence at every consonant onset
    y = x.copy(); t = []
    for i, (a, b, p) in enumerate(seg):
        if p not in HB.VOWELS and b - a >= 0.03:
            k0, k1 = idx(sr, a - 0.005, a + 0.005, n); y[k0:k1] = 0.0; t.append(i)
    out['cut 10 ms'] = (y, t, [('cut', 'jump'), ('cut', 'dip')])
    # 2 burst removed: everything above 2 kHz from 5 ms before to 15 ms after the release
    y = x.copy(); hp = filt(x, sr, 'high', 2000)
    for i in stops:
        k0, k1 = idx(sr, rel[i] - 0.005, rel[i] + 0.015, n); y[k0:k1] -= hp[k0:k1]
    out['no burst'] = (y, stops, [])      # the burst features are dropped (yardsticks.FEATS); kept as a record
    # 3 hold voicing removed (d heard as t): below 1 kHz in the hold of b d g
    y = x.copy(); lp = filt(x, sr, 'low', 1000); t = []
    for i in stops:
        a, b, p = seg[i]
        if p in ('b', 'd', 'g') and rel[i] - 0.01 > a + 0.025:
            k0, k1 = idx(sr, a + 0.015, rel[i] - 0.01, n); y[k0:k1] -= lp[k0:k1]; t.append(i)
    out['no hold voicing'] = (y, t, [('stop', 'hold_voice')])
    # 4 hiss at the closing: 3-8 kHz noise in the first 15 ms, 14 dB above what is there
    y = x.copy(); bp = lambda z: sosfiltfilt(butter(4, [3000, 8000], 'band', fs=sr, output='sos'), z)
    for i in stops:
        a, b, p = seg[i]; k0, k1 = idx(sr, a, a + 0.015, n)
        own = max(np.mean(bp(x)[k0:k1] ** 2), vref * 1e-5)      # at least -50 dB re the vowels: a silent closing gets audible hiss
        nz = bp(RNG.standard_normal(n))[k0:k1]; nz *= np.sqrt(own * (10 ** 1.4 - 1) / (np.mean(nz ** 2) + 1e-20))
        y[k0:k1] += nz
    out['closing hiss'] = (y, stops, [('stop', 'closing')])
    # 4b hiss in the hold (a hold that is not quiet): the same noise in the hold, 14 dB above what is there
    y = x.copy(); t = []
    for i in stops:
        a, b, p = seg[i]
        if rel[i] - 0.01 > a + 0.025:
            k0, k1 = idx(sr, a + 0.015, rel[i] - 0.01, n)
            own = max(np.mean(bp(x)[k0:k1] ** 2), vref * 1e-5)
            nz = bp(RNG.standard_normal(n))[k0:k1]; nz *= np.sqrt(own * (10 ** 1.4 - 1) / (np.mean(nz ** 2) + 1e-20))
            y[k0:k1] += nz; t.append(i)
    out['hold hiss'] = (y, t, [])     # stop.hold dropped: seen 77 %, the men's own holds differ by 12.6 dB (p75)
    # 5 breath after the release removed (p t k): above 1 kHz 10-40 ms after the release
    y = x.copy(); hp = filt(x, sr, 'high', 1000); t = []
    for i in stops:
        a, b, p = seg[i]
        if p in ('p', 't', 'k'):
            k0, k1 = idx(sr, rel[i] + 0.01, rel[i] + 0.04, n); y[k0:k1] -= hp[k0:k1]; t.append(i)
    out['no breath'] = (y, t, [('stop', 'breath')])
    # 6 fricative 10 dB down and low-passed at 3 kHz
    y = x.copy(); lp = filt(x, sr, 'low', 3000); t = []
    for i, (a, b, p) in enumerate(seg):
        if Y.FAM.get(p) == 'fric' and b - a >= 0.03:
            k0, k1 = idx(sr, a, b, n); y[k0:k1] = 0.316 * lp[k0:k1]; t.append(i)
    out['fricative dull'] = (y, t, [('fric', 'level'), ('fric', 'cent_oct')])
    # 6b voiced fricatives devoiced (z v dh zh jh: z "without flow"): below 1 kHz removed
    y = x.copy(); lp = filt(x, sr, 'low', 1000); t = []
    for i, (a, b, p) in enumerate(seg):
        if p in ('z', 'v', 'dh', 'zh', 'jh') and b - a >= 0.03:
            k0, k1 = idx(sr, a, b, n); y[k0:k1] -= lp[k0:k1]; t.append(i)
    out['fricative devoiced'] = (y, t, [('fric', 'voice')])
    # 7 a w (r, l) filled in to its vowels' level
    y = x.copy(); t = []; lf = S.band(100, 5000)
    for i, (a, b, p) in enumerate(seg):
        if p in ('w', 'r', 'l') and b - a >= 0.03:
            nb = [v for v in (Y.vowel_level(S, seg, i, -1), Y.vowel_level(S, seg, i, 1)) if v is not None]
            if not nb: continue
            lv = S.db(lf, a + 0.3 * (b - a), b - 0.3 * (b - a)); g = np.mean(nb) - lv
            if g < 6: continue      # a fill smaller than two men differ (glide depth p75 5.0 dB) is not a fault for this yardstick
            k0, k1 = idx(sr, a, b, n); r = np.ones(k1 - k0); e = min(int(0.005 * sr), (k1 - k0) // 2)
            r[:e] = np.linspace(0, 1, e); r[-e:] = np.linspace(1, 0, e)
            y[k0:k1] *= 1 + (10 ** (g / 20) - 1) * r; t.append(i)
    out['glide filled'] = (y, t, [('glide', 'depth')])
    # 7b a w (r, l) made silent: 12 dB down (session 2: "w in away is just silent"; added 2026-11-11)
    y = x.copy(); t = []
    for i, (a, b, p) in enumerate(seg):
        if p in ('w', 'r', 'l') and b - a >= 0.03:
            k0, k1 = idx(sr, a, b, n); r = np.ones(k1 - k0); e = min(int(0.005 * sr), (k1 - k0) // 2)
            r[:e] = np.linspace(0, 1, e); r[-e:] = np.linspace(1, 0, e)
            y[k0:k1] *= 1 + (10 ** (-12 / 20) - 1) * r; t.append(i)
    out['glide silent'] = (y, t, [('glide', 'depth')])
    # 7c an l (w r m n ng y) with hiss (session 2: "l in look ... has a hiss"): 3-8 kHz noise 10 dB below the glide's own
    #    0.1-5 kHz power
    y = x.copy(); t = []
    for i, (a, b, p) in enumerate(seg):
        if Y.FAM.get(p) == 'glide' and b - a >= 0.03:
            k0, k1 = idx(sr, a, b, n); nz = bp(RNG.standard_normal(n))[k0:k1]
            nz *= np.sqrt(0.1 * np.mean(lfw[k0:k1] ** 2) / (np.mean(nz ** 2) + 1e-20)); y[k0:k1] += nz; t.append(i)
    out['glide hiss'] = (y, t, [('glide', 'hiss')])
    # 8 pitch +75 cents on every other vowel (Praat overlap-add resynthesis)
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(np.asarray(x, float), sr)
    man = call(snd, 'To Manipulation', 0.005, 70, 500); tier = call(man, 'Extract pitch tier')
    vv = [i for i, (a, b, p) in enumerate(seg) if p in HB.VOWELS and b - a >= 0.08][::2]
    for i in vv:
        call(tier, 'Shift frequencies', seg[i][0], seg[i][1], CENTS / 100.0, 'semitones')
    call([tier, man], 'Replace pitch tier')
    y = call(man, 'Get resynthesis (overlap-add)').values[0]
    y = np.concatenate([y, np.zeros(max(0, n - len(y)))])[:n]
    out['pitch +75 cents'] = (y, vv, [('pitch', 'cents')])
    # 8b a wobbling note: +-75 cents at 5 Hz inside every other vowel ("pitch gliding a bit weird")
    man = call(snd, 'To Manipulation', 0.005, 70, 500); tier = call(man, 'Extract pitch tier')
    tt, ff = Y.pitch_track(x, sr); vw = [i for i, (a, b, p) in enumerate(seg) if p in HB.VOWELS and b - a >= 0.08][1::2]
    for i in vw:
        a, b, p = seg[i]; call(tier, 'Remove points between', a, b)
        for q in np.arange(a, b, 0.01):
            f0 = np.interp(q, tt[ff > 0], ff[ff > 0]) if (ff > 0).any() else 150.0
            call(tier, 'Add point', q, f0 * 2 ** (75 * np.sin(2 * np.pi * 5 * (q - a)) / 1200))
    call([tier, man], 'Replace pitch tier')
    y = call(man, 'Get resynthesis (overlap-add)').values[0]; y = np.concatenate([y, np.zeros(max(0, n - len(y)))])[:n]
    out['pitch wobble'] = (y, vw, [('pitch', 'dev90')])
    # 9 a 3 kHz low-pass of the whole phrase (muffled)
    out['low-pass 3 kHz'] = (filt(x, sr, 'low', 3000), None, [('balance', '3-5'), ('balance', '5-8'), ('balance', '8-12'), ('fric', 'cent_oct')])
    # 10 one band of the vowel spectrum 6 dB up or down (the other half of "muffled": ours +4.9 dB at 0.5-1 kHz, brief §2)
    for lo, hi, g in ((500, 1000, 6), (1000, 2000, 6), (2000, 3000, -6)):
        y = x + (10 ** (g / 20) - 1) * sosfiltfilt(butter(6, [lo, hi], 'band', fs=sr, output='sos'), x)
        out['%g-%g kHz %+d dB' % (lo / 1000, hi / 1000, g)] = (y, None, [('balance', '%g-%g' % (lo / 1000, hi / 1000))])
    return out


def main(which='full'):
    ph = dict(fast=bench.FAST, full=bench.FULL)[which]
    R = {}
    for f, i in ph:
        J, seg = Y.load('hb_%s_p%02d_r41' % (f, i))
        sr, x = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (f, i)))
        S0 = Y.Sig(x, sr, seg); T0 = Y.tokens(S0)
        # the clean file against itself after a Praat resynthesis with no change: what the pitch damage costs by itself
        for name, (y, touched, targets) in damages(x, sr, seg, S0).items():
            T1 = Y.tokens(Y.Sig(y, sr, seg))
            D, bal = Y.compare(T1, T0, seg)
            r = R.setdefault(name, {})
            for fam, ft in targets:
                c = r.setdefault('%s.%s' % (fam, ft), dict(t=[], u=[]))
                if fam == 'balance':
                    j = [k for k, (lo, hi) in enumerate(Y.BANDS) if '%g-%g' % (lo / 1000, hi / 1000) == ft][0]
                    c['t'].append(abs(bal[j]) > TL['balance'][j]); continue
                for (fm, k), dd in D.items():
                    if fm != fam or ft not in dd: continue
                    hit = Y.beyond(TL, fam, seg[k][2], ft, dd[ft])
                    (c['t'] if touched is None or k in touched else c['u']).append(hit)
        print('  %s p%02d' % (f, i), flush=True)
    out = {}
    print('%-17s %-18s %9s %9s  pass' % ('damage', 'feature', 'touched', 'untouched'))
    for name, r in R.items():
        for feat, c in r.items():
            t = float(np.mean(c['t'])) if c['t'] else None; u = float(np.mean(c['u'])) if c['u'] else None
            ok = t is not None and t >= 0.8 and (u is None or u <= 0.3)
            out.setdefault(name, {})[feat] = dict(touched=t, n_touched=len(c['t']), untouched=u, n_untouched=len(c['u']), passes=bool(ok))
            f_ = lambda v, n: '  -      ' if v is None else '%3.0f%% %4d' % (100 * v, n)
            print('%-17s %-18s %s %s  %s' % (name, feat, f_(t, len(c['t'])), f_(u, len(c['u'])), 'yes' if ok else 'NO'))
    json.dump(dict(which=which, cents=CENTS, result=out), open(os.path.join(Y.OUT, 'valid.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'full')
