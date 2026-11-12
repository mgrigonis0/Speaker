"""Step 4, first item (plan revision 7 decision 5, revision 8 decision 5): P1's table re-read by note on 3b's settings.

    python3 asp_bynote.py <tag> [--women]      -> research/runs/<tag>/asp_bynote.json and a table

P1 (runs/p1) read the breath noise at one pressure. Since 3b the breath rises with the note, and the aspiration source is
a flow ∝ Re² (v2, LeTalker), so V2_ASP's effect grows with the note. Per token, ours − the singer at the same timing
(dB re each file's own vowels, 0.1-5 kHz, as yardsticks.Sig), split by the singer's note on the next vowel:
  breath after p t k   10-40 ms after the singer's release (yardsticks.release_time on the singer, P1's window), 0.3-3 and 3-8 kHz
  colour after p t k   power-weighted mean frequency 1-10 kHz, 5-30 ms after the singer's release (kHz, ours and singer)
  h                    middle half of the label: 0.3-3 and 1-10 kHz; mean frequency 1-10 kHz
Note bands: m1.NOTE_BANDS (men) / m1.NOTE_BANDS_W (women). The note of a token = the singer's median F0 in the middle 60 %
of the next vowel (none voiced: the token is left out of the by-note rows, kept in "all").
Measures only; no body change. The value of V2_ASP changes only with listening pairs (plan revision 6 decision 3).
"""
import os, sys, json
import numpy as np
import cfg  # noqa: F401
import bench, human_bench as HB, yardsticks as Y, m1

PTK = ('p', 't', 'k')


def note_after(seg, i, T):
    t, f = T
    for a, b, p in seg[i + 1:i + 4]:
        if p in HB.VOWELS:
            m = (t >= a + 0.2 * (b - a)) & (t < b - 0.2 * (b - a)) & (f > 0)
            return float(np.median(f[m])) if m.sum() >= 3 else None
    return None


def kHz(S, a, b):
    return 2 ** S.cent(a, b, 1000, 10000) / 1000


def tokens(tag, phrases):
    R = []
    for f, i in phrases:
        fn = bench.fn_of(f, i, tag)
        try:
            J, seg = Y.load(fn)
        except Exception as e:
            print('  skip', fn, repr(e)[:80]); continue
        so, xo = HB.read_wav(os.path.join(HB.REN, fn + '.wav'))
        sm, xm = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (f, i)))
        O, M = Y.Sig(xo, so, seg), Y.Sig(xm, sm, seg)
        T = Y.pitch_track(xm, sm)
        for k, (a, b, p) in enumerate(seg):
            if b - a < 0.03 or p not in PTK + ('hh',): continue
            r = dict(file=f, phrase=i, idx=k, phone=p, note=note_after(seg, k, T))
            if p in PTK:
                tr = Y.release_time(M, a, b)
                for S, w in ((O, 'o'), (M, 'm')):
                    r[w + '_lo'] = S.db(S.band(300, 3000), tr + 0.01, tr + 0.04)
                    r[w + '_hi'] = S.db(S.band(3000, 8000), tr + 0.01, tr + 0.04)
                    r[w + '_khz'] = kHz(S, tr + 0.005, tr + 0.03)
            else:
                d = b - a; m0, m1_ = a + 0.25 * d, b - 0.25 * d
                for S, w in ((O, 'o'), (M, 'm')):
                    r[w + '_lo'] = S.db(S.band(300, 3000), m0, m1_)
                    r[w + '_hi'] = S.db(S.band(1000, 10000), m0, m1_)
                    r[w + '_khz'] = kHz(S, m0, m1_)
            R.append(r)
    return R


def table(R, women):
    bands = m1.NOTE_BANDS_W if women else m1.NOTE_BANDS
    out = {}
    for kind, sel in (('ptk', lambda r: r['phone'] in PTK), ('h', lambda r: r['phone'] == 'hh')):
        rows = {}
        groups = [('all', [r for r in R if sel(r)])]
        groups += [(name, [r for r in R if sel(r) and r['note'] and lo <= r['note'] < hi]) for lo, hi, name in bands]
        for name, g in groups:
            if not g: rows[name] = dict(n=0); continue
            med = lambda k: float(np.median([r[k] for r in g]))
            rows[name] = dict(n=len(g), lo=float(np.median([r['o_lo'] - r['m_lo'] for r in g])),
                              hi=float(np.median([r['o_hi'] - r['m_hi'] for r in g])),
                              khz_o=med('o_khz'), khz_m=med('m_khz'))
        # slope of ours - singer against log2(note / 195) (the same origin as m1's; a slope does not depend on it)
        g = [r for r in R if sel(r) and r['note']]
        sl = {}
        for k in ('lo', 'hi'):
            if len(g) >= 6:
                x = np.log2(np.array([r['note'] for r in g]) / 195.0); y = np.array([r['o_' + k] - r['m_' + k] for r in g])
                sl[k] = float(np.polyfit(x, y, 1)[0])
        out[kind] = dict(rows=rows, slope_db_per_oct=sl)
    return out


def show(T, tag, women):
    lab = {'ptk': ('breath after p t k (10-40 ms after the release)', '0.3-3', '3-8'),
           'h': ('h (middle half)', '0.3-3', '1-10')}
    for kind in ('ptk', 'h'):
        t, a, b = lab[kind]
        print('\n== %s %s: ours - %s, dB; mean frequency 1-10 kHz, ours / singer' % (tag, t, 'singer' if women else 'man'))
        print('%-10s %4s %8s %8s %12s' % ('note', 'n', a, b, 'kHz o / s'))
        for name, o in T[kind]['rows'].items():
            if not o['n']: print('%-10s %4d' % (name, 0)); continue
            print('%-10s %4d %+8.1f %+8.1f %6.1f / %.1f' % (name, o['n'], o['lo'], o['hi'], o['khz_o'], o['khz_m']))
        sl = T[kind]['slope_db_per_oct']
        if sl: print('%-10s      %+8.1f %+8.1f  dB / octave of the note' % ('slope', sl.get('lo', np.nan), sl.get('hi', np.nan)))


if __name__ == '__main__':
    tag = sys.argv[1]; women = '--women' in sys.argv
    R = tokens(tag, bench.FULL_W if women else bench.FULL)
    T = table(R, women)
    os.makedirs(os.path.join(bench.RUNS, tag), exist_ok=True)
    json.dump(dict(tag=tag, women=women, table=T, tokens=R), open(os.path.join(bench.RUNS, tag, 'asp_bynote.json'), 'w'), indent=1)
    show(T, tag, women)
