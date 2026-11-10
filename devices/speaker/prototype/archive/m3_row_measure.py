"""Phase M3: measured control from the VocalSet "Row, row, row your boat" lines (excerpts/straight + spoken).
Part 1: the three "row"s. /r/ = an F3 dip (and F2 dip); measured from the formant tracks, not from labels:
  - r span = frames around the F3 minimum where F3 is below baseline - 0.5 (baseline - min)  (half-depth width);
  - r transition into the vowel = time from 90 % to 10 % of the dip depth on the exit side;
  - /oU/ glide = F2 (and F1) at 30 % and 90 % of the vowel between two r's, and the time of half of that F2 change.
Fit group: male singers m1-m7, m10, m11 (m8 has no straight take, m9 sings an octave up); held out: female f1-f9.
Output: renders/m3_row_measure.json, fig/m3_row_<singer>.png."""
import os, sys, json, glob
import numpy as np
import parselmouth

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, 'refs', 'vocalset')
FIG = os.path.join(HERE, '..', 'research', 'fig')
MALE = ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7', 'm10', 'm11']
FEMALE = ['f%d' % i for i in range(1, 10)]
DT = 0.005


def path(s, style):
    sex = 'male' if s[0] == 'm' else 'female'
    return os.path.join(REF, '%s%s' % (sex, s[1:]), 'excerpts', style, '%s_row_%s.wav' % (s, style))


def best_ceiling(snd, sex, f0_floor):
    """formant ceiling per singer: the one giving the steadiest F1-F3 over the sung part (Escudero et al. 2009 style)."""
    pi = snd.to_pitch(time_step=0.01, pitch_floor=f0_floor)
    best = None
    for ceil in (np.arange(4000, 5751, 250) if sex == 'm' else np.arange(5000, 6501, 250)):
        fm = snd.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=float(ceil))
        ts = [x for x in np.arange(0.2, min(snd.duration, 4.0), 0.01) if pi.get_value_at_time(x)]
        cost = 0
        for k in (1, 2, 3):
            v = np.array([fm.get_value_at_time(k, x) or np.nan for x in ts])
            d = np.abs(np.diff(np.log(v)))
            cost += np.nanmedian(d)
        if best is None or cost < best[0]: best = (cost, ceil)
    return float(best[1])


def tracks(wav, sex):
    snd = parselmouth.Sound(wav)
    ceil = best_ceiling(snd, sex, 60 if sex == 'm' else 120)
    fm = snd.to_formant_burg(time_step=DT, max_number_of_formants=5,
                             maximum_formant=ceil, window_length=0.03)
    pi = snd.to_pitch(time_step=DT, pitch_floor=60 if sex == 'm' else 120, pitch_ceiling=500 if sex == 'm' else 900)
    it = snd.to_intensity(time_step=DT, minimum_pitch=80)
    t = np.arange(0, snd.duration, DT)
    F = np.array([[fm.get_value_at_time(k, x) or np.nan for x in t] for k in (1, 2, 3)])
    f0 = np.array([pi.get_value_at_time(x) or np.nan for x in t])
    I = np.array([it.get_value(x) or np.nan for x in t])
    tracks.ceiling = ceil
    return t, F, f0, I


def smooth(x, n=5):
    y = x.copy(); good = ~np.isnan(x)
    if good.sum() < n: return y
    xi = np.interp(np.arange(len(x)), np.where(good)[0], x[good])
    k = np.ones(n) / n
    y = np.convolve(xi, k, 'same'); y[~good] = np.nan
    return y


def voiced_spans(f0, I, min_len=0.08):
    v = ~np.isnan(f0) & (I > np.nanmax(I) - 30)
    spans, a = [], None
    for i, x in enumerate(np.append(v, False)):
        if x and a is None: a = i
        if not x and a is not None:
            if (i - a) * DT >= min_len: spans.append((a, i))
            a = None
    return spans


def medfilt(x, n=9):
    import scipy.signal as ss
    good = ~np.isnan(x)
    xi = np.interp(np.arange(len(x)), np.where(good)[0], x[good])
    y = ss.medfilt(xi, n); y = np.convolve(y, np.ones(5) / 5, 'same'); y[~good] = np.nan
    return y


def first_note_end(t, f0, I):
    sp = voiced_spans(f0, I)
    a0 = sp[0][0]
    c0 = np.nanmedian(f0[a0 + int(0.3 / DT):a0 + int(1.5 / DT)])   # settled first note (the onset scoops up)
    up = np.where(1200 * np.log2(f0 / c0) > 150)[0]
    up = up[up > a0 + int(0.8 / DT)]
    return a0, (up[0] if len(up) else a0 + int(4 / DT))


def measure(s):
    import scipy.signal as ss
    sex = s[0]
    t, F, f0, I = tracks(path(s, 'straight'), sex)
    f1, f2, f3 = (medfilt(F[k]) for k in range(3))
    a0, end = first_note_end(t, f0, I)
    # r = F3 dips (prominence >= 200 Hz) inside "row row row" (onset - 50 ms .. the rise to "your")
    lo = max(0, a0 - int(0.05 / DT))
    seg = -np.nan_to_num(f3[lo:end], nan=-np.nanmax(f3))
    pk, pr = ss.find_peaks(seg, prominence=200, distance=int(0.4 / DT))
    keep = np.argsort(pr['prominences'])[::-1][:3]
    pk = np.sort(pk[keep])
    w50 = ss.peak_widths(seg, pk, rel_height=0.5)
    w90 = ss.peak_widths(seg, pk, rel_height=0.9)
    out = dict(singer=s, ceiling=tracks.ceiling, r=[], ow=[])
    rs = []
    for j, c in enumerate(pk):
        ci = lo + c; rs.append(ci)
        a50, b50 = lo + w50[2][j], lo + w50[3][j]
        a90, b90 = lo + w90[2][j], lo + w90[3][j]
        out['r'].append(dict(t=round(t[ci], 3), first=bool(ci - a0 < int(0.12 / DT)),
                             dur50=round((b50 - a50) * DT, 3),
                             dur90=round((b90 - a90) * DT, 3) if (b90 - a90) * DT < 0.6 else None,
                             exit=round((b90 - ci) * DT, 3) if (b90 - ci) * DT < 0.35 else None,
                             entry=round((ci - a90) * DT, 3) if (ci - a90) * DT < 0.35 else None,
                             f3_min=round(float(f3[ci])), dip=None,
                             f2_at_r=round(float(f2[ci])),
                             level_dip_db=round(float(np.nanmax(I[int(b90):int(b90) + int(0.3 / DT)]) - I[ci]), 1)))
        out['r'][-1]['dip'] = round(float(np.nanmedian(f3[int(b90):int(b90) + int(0.2 / DT)]) - f3[ci]))
        # vowel between this r's 90 % exit and the next r's 90 % entry (or the rise to "your")
        va = int(b90)
        vb = int(lo + w90[2][j + 1]) if j + 1 < len(pk) else end
        L = vb - va
        if L < int(0.15 / DT): continue
        def at(x, f): w = int(0.02 / DT); i = va + int(x * L); return float(np.nanmedian(f[i - w:i + w]))
        F2 = [at(x, f2) for x in (0.2, 0.5, 0.8)]; F1 = [at(x, f1) for x in (0.2, 0.5, 0.8)]
        out['ow'].append(dict(dur=round(L * DT, 3), F1=[round(x) for x in F1], F2=[round(x) for x in F2],
                              f2_change_pct_20_80=round(100 * (F2[2] / F2[0] - 1), 1),
                              f1_change_pct_20_80=round(100 * (F1[2] / F1[0] - 1), 1)))
    plot(s, t, f1, f2, f3, f0, rs, out)
    return out


def plot(s, t, f1, f2, f3, f0, rs, out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    os.makedirs(FIG, exist_ok=True)
    fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
    for f, c in ((f1, 'C0'), (f2, 'C1'), (f3, 'C2')): ax[0].plot(t, f, c, lw=1)
    for r, c in zip(out['r'], rs):
        ax[0].axvspan(t[c] - (r['entry'] or r['dur50'] / 2), t[c] + (r['exit'] or r['dur50'] / 2), color='k', alpha=0.1)
    ax[0].set_ylim(0, 4000); ax[0].set_ylabel('F1-F3 Hz'); ax[0].set_title('%s: r spans (grey)' % s)
    ax[1].plot(t, f0, 'k', lw=1); ax[1].set_ylabel('F0 Hz'); ax[1].set_xlim(0, min(t[-1], 6))
    fig.savefig(os.path.join(FIG, 'm3_row_%s.png' % s), dpi=80); plt.close(fig)


def summary(rows):
    def col(key, sub, first=None, fn=None):
        v = [(fn(x) if fn else x.get(key)) for r in rows for x in r[sub]
             if (first is None or x.get('first') == first)]
        v = np.array([x for x in v if x is not None], float)
        return dict(n=len(v), med=round(float(np.median(v)), 3), p25=round(float(np.percentile(v, 25)), 3),
                    p75=round(float(np.percentile(v, 75)), 3)) if len(v) else None
    return dict(r_dur50_mid=col('dur50', 'r', False), r_dur90_mid=col('dur90', 'r', False),
                r_entry_mid=col('entry', 'r', False), r_exit=col('exit', 'r'), r_dur50_first=col('dur50', 'r', True),
                r_f3_min=col('f3_min', 'r'), r_f3_dip=col('dip', 'r'), r_f2=col('f2_at_r', 'r'),
                r_level_dip=col('level_dip_db', 'r'),
                ow_F2_20=col(None, 'ow', fn=lambda x: x['F2'][0]), ow_F2_80=col(None, 'ow', fn=lambda x: x['F2'][2]),
                ow_F1_20=col(None, 'ow', fn=lambda x: x['F1'][0]), ow_F1_80=col(None, 'ow', fn=lambda x: x['F1'][2]),
                ow_f2_change=col('f2_change_pct_20_80', 'ow'), ow_f1_change=col('f1_change_pct_20_80', 'ow'),
                ow_dur=col('dur', 'ow'))


def main():
    res = {}
    for grp, ss in (('male', MALE), ('female', FEMALE)):
        rows = []
        for s in ss:
            try:
                rows.append(measure(s))
            except Exception as e:
                print(s, 'failed', e)
        res[grp] = dict(per_singer=rows, summary=summary(rows))
        print('==', grp)
        for r in rows:
            print(' %-4s ceil %4d r50/90:' % (r['singer'], r['ceiling']),
                  ' '.join('%.2f/%s%s' % (x['dur50'], '%.2f' % x['dur90'] if x['dur90'] else '-', '*' if x['first'] else '') for x in r['r']),
                  ' dip', [x['dip'] for x in r['r']], ' ow F2 20/80', [x['F2'][0::2] for x in r['ow']])
        for k, v in res[grp]['summary'].items(): print('   %-12s %s' % (k, v))
    json.dump(res, open(os.path.join(HERE, '..', 'renders', 'm3_row_measure.json'), 'w'), indent=1)


if __name__ == "__main__" and len(sys.argv) == 1:
    main()


# ---- Part 2: consonant timing against the note change, and the phrase end ----
def f0_mid_cross(t, f0, i0, i1, lo_c, hi_c):
    """time where F0 crosses the midpoint (cents) between two notes, searched in frames i0..i1."""
    mid = 0.5 * (lo_c + hi_c)
    c = 1200 * np.log2(f0[i0:i1])
    k = np.where(~np.isnan(c) & (c > mid))[0]
    return t[i0 + k[0]] if len(k) else np.nan


def measure2(s):
    sex = s[0]
    t, F, f0, I = tracks(path(s, 'straight'), sex)
    f2 = medfilt(F[1]); Is = medfilt(I, 5)
    a0, end = first_note_end(t, f0, I)
    cC = np.nanmedian(1200 * np.log2(f0[a0 + int(0.3 / DT):a0 + int(1.5 / DT)]))
    out = dict(singer=s)
    # "your": C -> D (+200 c). y = F2 maximum within +-0.35 s of the pitch change
    w = int(0.35 / DT)
    tD = f0_mid_cross(t, f0, end - w, end + w, cC, cC + 200)
    iD = int(round(tD / DT))
    k = iD - w + int(np.nanargmax(f2[iD - w:iD + w]))
    out['y_f2_peak_minus_note'] = round(float(t[k] - tD), 3)
    out['y_f2_peak'] = round(float(f2[k]))
    # "boat": D -> E (+400 c), first crossing after "your"
    j0 = iD + int(0.2 / DT)
    tE = f0_mid_cross(t, f0, j0, j0 + int(1.5 / DT), cC + 200, cC + 400)
    if not np.isnan(tE):
        iE = int(round(tE / DT))
        seg = Is[iE - w:iE + w]
        kb = int(np.nanargmin(seg)); m = seg[kb]
        ref = min(np.nanmax(seg[:kb]) if kb > 0 else np.nan, np.nanmax(seg[kb:]))
        half = m + 0.5 * (ref - m)
        a = kb
        while a > 0 and seg[a - 1] < half: a -= 1
        b = kb
        while b < len(seg) - 1 and seg[b + 1] < half: b += 1
        out['b_closure_mid_minus_note'] = round(float(t[iE - w + kb] - tE), 3)
        out['b_release_minus_note'] = round(float(t[iE - w + b] - tE), 3)
        out['b_dip_db'] = round(float(ref - m), 1)
        out['b_halfdepth_dur'] = round((b - a + 1) * DT, 3)
    # phrase end: last voiced frame; the final /m/ = last stretch where F1-band level drops (intensity step)
    sp = voiced_spans(f0, I, min_len=0.05)
    last = sp[-1]
    vi = Is[last[0]:last[1]]
    pk = np.nanmax(vi)
    # decay: time from the last frame within 6 dB of the last note's peak to the end of voicing
    k6 = np.where(vi > pk - 6)[0][-1]
    out['last_note_dur'] = round((last[1] - last[0]) * DT, 3)
    out['end_fade_6db_to_off'] = round((len(vi) - k6) * DT, 3)
    return out


def main2():
    res = json.load(open(os.path.join(HERE, '..', 'renders', 'm3_row_measure.json')))
    for grp, ss in (('male', MALE), ('female', FEMALE)):
        rows = []
        for s in ss:
            try:
                rows.append(measure2(s))
            except Exception as e:
                print(s, 'failed', repr(e))
        res[grp]['timing'] = rows
        keys = sorted({k for r in rows for k in r if k != 'singer'})
        summ = {}
        for k in keys:
            v = np.array([r[k] for r in rows if k in r and r[k] is not None and not np.isnan(r[k])], float)
            summ[k] = dict(n=len(v), med=round(float(np.median(v)), 3), p25=round(float(np.percentile(v, 25)), 3),
                           p75=round(float(np.percentile(v, 75)), 3))
        res[grp]['timing_summary'] = summ
        print('==', grp)
        for r in rows: print(' ', r)
        for k, v in summ.items(): print('   %-26s %s' % (k, v))
    json.dump(res, open(os.path.join(HERE, '..', 'renders', 'm3_row_measure.json'), 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'timing':
    main2()
