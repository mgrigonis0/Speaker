"""d36: pitch steadiness when F0 sits above the vowel's F1 — real singers vs ours (NEXT_CHAT §5.1).
Close vowels iy / uw (F1 ~300-400 Hz) and the glides y / w into the next vowel, sung where F0 is near or above F1:
women A4-C5 (here: midi 67-76), men E4-A4 (midi 62-70). Per segment (5 ms pitch track, parselmouth ac):
  jump   share of 10 ms steps with |dF0| > 100 cents (vibrato at 5.5 Hz / +-100 c peaks at ~35 c per 10 ms)
  maxj   the largest 10 ms step, cents
  bend   F0 in the last 40 ms of the vowel minus its middle, cents (the user's "to" bend: ours +140..+440)
  sd     sd of cents around a 50 ms running median (fast wobble)
Reals keep real note changes (melismas) inside a vowel, so their jump share is an upper bound for a clean voice.
    python3 d36_f1cross.py refs F|M          (library, sung)
    python3 d36_f1cross.py ours F|M [words]  (env = body; F uses V2_VOICE=1 unless set)"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RANGE = dict(F=(67, 76), M=(62, 70))
CLOSE = ('iy', 'uw', 'ih', 'uh')
OURS_CLOSE = ('ii', 'uu', 'ih', 'uh', 'iy', 'uw')


def track(x, sr, hi=1200):
    P = parselmouth.Sound(np.asarray(x, float), sr).to_pitch_ac(time_step=0.005, pitch_floor=120, pitch_ceiling=hi,
                                                                voicing_threshold=0.35)
    return P.xs(), P.selected_array['frequency']


def seg_stats(t, f, a, b, bend_ok=True):
    s = (t >= a) & (t <= b) & (f > 0)
    if s.sum() < 8: return None
    c = 1200 * np.log2(f[s] / 440.0); tt = t[s]
    d = np.abs(c[2:] - c[:-2])                                     # 10 ms steps
    gap = (tt[2:] - tt[:-2]) < 0.0125                               # only across voiced neighbours
    d = d[gap] if gap.any() else np.zeros(1)
    k = 5; med = np.array([np.median(c[max(0, i - k):i + k + 1]) for i in range(len(c))])
    mid = c[(tt > a + 0.35 * (b - a)) & (tt < a + 0.65 * (b - a))]; end = c[tt > tt.max() - 0.04]
    bend = float(np.mean(end) - np.mean(mid)) if (bend_ok and len(mid) and len(end) and b - a >= 0.15) else np.nan
    return dict(jump=float((d > 100).mean()), maxj=float(d.max()), bend=bend, sd=float(np.std(c - med)),
                midi=float(69 + np.median(c) / 100), voiced=float(s.sum() * 0.005 / max(b - a, 1e-3)))


def summ(rows, label):
    if not rows: print(label, 'none'); return {}
    A = {k: np.array([r[k] for r in rows], float) for k in rows[0]}
    out = dict(n=len(rows), jump=float(A['jump'].mean()), jump_any=float((A['jump'] > 0).mean()),
               maxj_p90=float(np.percentile(A['maxj'], 90)), bend_med=float(np.nanmedian(A['bend'])) if np.isfinite(A['bend']).any() else np.nan,
               bend_p90abs=float(np.nanpercentile(np.abs(A['bend']), 90)) if np.isfinite(A['bend']).any() else np.nan,
               sd=float(np.median(A['sd'])), voiced=float(np.median(A['voiced'])))
    print('%-28s n %3d  jump %.3f (any %.2f)  maxj p90 %4.0f c  bend med %+4.0f |p90| %4.0f c  sd %4.1f c  voiced %.2f'
          % (label, out['n'], out['jump'], out['jump_any'], out['maxj_p90'], out['bend_med'], out['bend_p90abs'], out['sd'], out['voiced']))
    return out


def refs_run(sex):
    import refs
    lo, hi = RANGE[sex]; R = {}
    for kind, seq in [('vowel', None), ('glide y+V', 'y'), ('glide w+V', 'w')]:
        rows = []
        if kind == 'vowel':
            toks = [(t, k) for v in CLOSE for t, k in refs.find_phones([v], mode='sung', sex=sex)]
        else:
            toks = refs.find_phones([seq], mode='sung', sex=sex)
        for tok, k in toks:
            ph = tok['phones']
            if kind == 'vowel':
                a, b = ph[k][0], ph[k][1]
                if b - a < 0.12: continue
            else:
                if k + 1 >= len(ph): continue
                a, b = ph[k][0], ph[k + 1][1]
                if ph[k + 1][1] - ph[k + 1][0] < 0.08: continue
            try: x, sr, t0 = refs.load(tok, pad=0.05)
            except Exception: continue
            t, f = track(x, sr); t = t + t0
            st = seg_stats(t, f, a, b, bend_ok=(kind == 'vowel'))
            if st is None or not (lo <= st['midi'] <= hi): continue
            st['spk'] = tok['speaker']; rows.append(st)
            if len(rows) >= 250: break
        R[kind] = summ([{k_: v for k_, v in r.items() if k_ != 'spk'} for r in rows], '%s %s midi %d-%d' % (sex, kind, lo, hi))
    return R


WORDS = dict(F=[('me', 69), ('me', 72), ('you', 69), ('you', 72), ('to you', 71), ('we', 69), ('see', 74), ('who', 71)],
             M=[('me', 64), ('me', 67), ('you', 64), ('you', 67), ('to you', 66), ('we', 64), ('see', 69), ('who', 66)])


def ours_run(sex, words=None):
    import line_probe as LP
    lo, hi = RANGE[sex]; rows_v, rows_g, per = [], [], []
    for w, m in (words or WORDS[sex]):
        n = len(w.split()); notes = [(m, 0.6)] * n
        y, fs, art = LP.render_ours(w, notes); x = np.nan_to_num(np.asarray(y, float)); sr = int(fs)
        t, f = track(x, sr)
        ev = sorted([(a, b, ph) for k_, ph, a, b, p in art['events'] if b > a])
        ends = np.cumsum([d for _, d in art['notes']])
        for i, (va, vn) in enumerate(art['vowel_targets']):
            vb = min([a for a, b, ph in ev if a > va + 0.02] + [ends[min(i, len(ends) - 1)]])
            if vn in OURS_CLOSE and vb - va >= 0.12:
                st = seg_stats(t, f, va + 0.02, vb)
                if st: st['err'] = (st['midi'] - m) * 100; rows_v.append(st); per.append((w, m, vn, st))
            # a glide that ends at this vowel's start: glide + vowel
            for a, b, ph in ev:
                if ph in ('j', 'w', 'y') and abs(b - va) < 0.03:
                    st = seg_stats(t, f, a, vb, bend_ok=False)
                    if st: rows_g.append(st); per.append((w, m, ph + '+V', st))
    for w, m, ph, st in per:
        print('  %-7s midi %d %-5s jump %.2f maxj %4.0f bend %+5.0f sd %4.1f err %+5.0f c voiced %.2f'
              % (w, m, ph, st['jump'], st['maxj'], st['bend'], st['sd'], st.get('err', np.nan), st['voiced']))
    tag = os.environ.get('TAG', 'ours')
    R = dict(vowel=summ([{k: v for k, v in r.items() if k != 'err'} for r in rows_v], '%s %s vowel' % (tag, sex)),
             glide=summ(rows_g, '%s %s glides' % (tag, sex)),
             err_med=float(np.median([abs(st['err']) for *_, st in per if 'err' in st])) if per else np.nan)
    print('%s %s |pitch error| median %.0f c' % (tag, sex, R['err_med']))
    return R


HB = ('Happy birthday to you', [62, 62, 64, 62, 67, 66], [0.35, 0.35, 0.35, 0.35, 0.35, 1.0])


def line_run(text=HB[0], mel=HB[1], durs=HB[2], shifts=(0, 5, 10)):
    """every vowel of a sung line: pitch error to the note, 10 ms jumps, the bend in its last 40 ms (before the next
    consonant) — the user's Happy birthday "to" bend. Returns the worst |bend| and the share of vowels within 50 c."""
    import line_probe as LP
    tag = os.environ.get('TAG', 'ours'); R = {}
    for sh in shifts:
        notes = [(m + sh, d) for m, d in zip(mel, durs)]
        y, fs, art = LP.render_ours(text, notes); x = np.nan_to_num(np.asarray(y, float)); sr = int(fs)
        t, f = track(x, sr)
        ev = sorted([(a, b, ph) for k_, ph, a, b, p in art['events'] if b > a])
        ends = np.cumsum([d for _, d in art['notes']]); rows = []
        for i, (va, vn) in enumerate(art['vowel_targets']):
            nxt = [v_ for v_, _ in art['vowel_targets'] if v_ > va + 0.02]
            vb = min([a for a, b, ph in ev if a > va + 0.02] + [ends[-1]] + nxt)
            st = seg_stats(t, f, va + 0.02, vb, bend_ok=(i < len(art['vowel_targets']) - 1))
            if st is None: rows.append(None); continue
            ni = min(int(np.searchsorted(ends, va + 0.03)), len(notes) - 1)
            st['err'] = (st['midi'] - notes[ni][0]) * 100; rows.append(st)
        print('%s shift %+d: ' % (tag, sh) + '  '.join('%s %+4.0f/%+4.0f/%3.0f' % (vn, r['err'], r['bend'] if np.isfinite(r['bend']) else 0, r['maxj'])
                                                     if r else '%s --' % vn for (va, vn), r in zip(art['vowel_targets'], rows)))
        ok = [r for r in rows if r]
        R[sh] = dict(within50=float(np.mean([abs(r['err']) < 50 for r in ok])), worst_bend=float(np.nanmax([abs(r['bend']) for r in ok] + [0])),
                     maxj=float(max(r['maxj'] for r in ok)), rows=[(vn, r) for (va, vn), r in zip(art['vowel_targets'], rows)])
    print('%s line: within50 %s  worst |bend| %s  max 10ms jump %s' % (tag, [round(R[s]['within50'], 2) for s in shifts],
          [int(R[s]['worst_bend']) for s in shifts], [int(R[s]['maxj']) for s in shifts]))
    return R


if __name__ == '__main__':
    mode, sex = sys.argv[1], sys.argv[2]
    out = os.path.join(HERE, '..', 'research', 'runs', 'd36'); os.makedirs(out, exist_ok=True)
    if mode == 'hb':
        if 'V2_VOICE' not in os.environ: os.environ['V2_VOICE'] = '1' if sex == 'F' else '0'
        R = line_run(shifts=(0, 5, 10) if sex == 'F' else (-12, -7, -2))
        json.dump({str(k): dict(v, rows=[(vn, r) for vn, r in v['rows']]) for k, v in R.items()},
                  open(os.path.join(out, 'hb_%s_%s.json' % (os.environ.get('TAG', 'ours'), sex)), 'w'), indent=1, default=float)
    elif mode == 'refs':
        R = refs_run(sex); json.dump(R, open(os.path.join(out, 'f1cross_refs_%s.json' % sex), 'w'), indent=1)
    else:
        if sex == 'F' and 'V2_VOICE' not in os.environ:
            print('note: set V2_VOICE=1 (soprano) in the env before running ours F'); sys.exit(1)
        ws = [(a.split(':')[0].replace('_', ' '), int(a.split(':')[1])) for a in sys.argv[3:]] or None
        R = ours_run(sex, ws)
        json.dump(R, open(os.path.join(out, 'f1cross_%s_%s.json' % (os.environ.get('TAG', 'ours'), sex)), 'w'), indent=1)
