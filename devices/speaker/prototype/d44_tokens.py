"""d44: the token table — every phone of every utterance, measured once, so that any question about what singers (and
we) do is a query, not a new script. One row per phone token:
  id, corpus, singer, sex, mode, i, ph, prev, next, t0, t1, dur, cls (vowel / stop / fric / nasal / liquid / glide / h /
  affric / sil), note midi (if known), f0 (median, Hz), voiced (share of 5 ms frames with a pitch),
  lev (dB, middle 60 %), lev_rel (re the nearest vowel's middle 40 %), b0..b6 (band levels 0-1 / 1-2 / 2-4 / 4-6 / 6-8 /
  8-11 / 11-16 kHz re the token's own broadband level; NaN above Nyquist), centroid, peak (1-16 kHz, Hz),
  rise / fall (largest 2 ms change of a 4 ms envelope within 30 ms of the start / end, dB, floored at -60 dB re the
  utterance's loudest 50 ms), dip (the envelope's lowest point within 30 ms of the end re the middle level),
  F1/F2/F3 at 20 / 50 / 80 % and F2 at 5 / 10 / 90 / 95 % (Burg, 5 formants to 5 kHz for men, 5.5 for women),
  vowel extras: h1h2 (dB, from the spectrum at f0), f0 trajectory: att (cents re the note, first 50 ms of the voiced part),
  vib_rate / vib_ext (Hz, cents; vowels >= 0.4 s), drift (cents / s over the middle);
  stops: burst share 11-16 and 16-22 kHz re 2-6 kHz in [end-4 ms, end+10 ms], vot (s from the label's end to voicing),
  clos_lev (middle of the stop re the next vowel).
    python3 d44_tokens.py SRC [SRC ...]      -> research/runs/d44/tokens_<src>.parquet (src 'ours:TAG' -> ours_TAG)
Sources as in d44_corpus.py. Runs utterances in 2 processes."""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd44')
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw ax ix axr'.split())
CLS = {**{p: 'stop' for p in 'p b t d k g'.split()}, **{p: 'fric' for p in 'f v th dh s z sh zh'.split()},
       **{p: 'nasal' for p in 'm n ng'.split()}, 'l': 'liquid', 'r': 'liquid', 'w': 'glide', 'y': 'glide',
       'hh': 'h', 'h': 'h', 'ch': 'affric', 'jh': 'affric', 'sil': 'sil'}
BANDS = [(0, 1000), (1000, 2000), (2000, 4000), (4000, 6000), (6000, 8000), (8000, 11000), (11000, 16000)]


def cls(p): return 'vowel' if p in V else CLS.get(p, 'other')


def db(p): return 10 * np.log10(p + 1e-20)


def measure(u):
    import parselmouth
    from scipy.signal import welch
    try: x, sr = u['load']()
    except Exception as e: return []
    x = np.nan_to_num(np.asarray(x, float)); pk = np.abs(x).max()
    if pk <= 0 or len(x) < sr * 0.2: return []
    x = x / pk; n = len(x)
    snd = parselmouth.Sound(x, sr)
    pt = snd.to_pitch_cc(time_step=0.005, pitch_floor=60 if u['sex'] == 'M' else 100, pitch_ceiling=900 if u['sex'] == 'M' else 1300)
    pts = np.array(pt.xs()); pf = pt.selected_array['frequency']
    fm = snd.to_formant_burg(0.005, 5, 5000 if u['sex'] == 'M' else 5500)
    fts = np.array(fm.ts()); FF = np.array([[fm.get_value_at_time(k, t) for t in fts] for k in (1, 2, 3)])
    # 4 ms envelope at 1 ms steps
    w = int(0.004 * sr); h = int(0.001 * sr); c = np.concatenate([[0], np.cumsum(x * x)])
    idx = np.arange(0, n - w, h); env = db((c[idx + w] - c[idx]) / w); et = idx / sr
    loud = np.max(np.convolve(10 ** (env / 10), np.ones(50) / 50, mode='same')) if len(env) > 50 else 1
    env = np.maximum(env, db(loud) - 60)
    P = [p for p in u['phones'] if p[1] > p[0]]
    rows = []; notes = u.get('notes') or []

    def seg(a, b): return x[max(0, int(a * sr)):min(n, int(b * sr))]

    def lev(a, b):
        s = seg(a, b); return db(np.mean(s * s)) if len(s) > 16 else np.nan

    def fat(k, t):
        if len(fts) == 0: return np.nan
        j = np.searchsorted(fts, t); j = min(max(j, 0), len(fts) - 1); return FF[k][j] if abs(fts[j] - t) < 0.006 else np.nan

    vmid = {}
    for i, (a, b, p) in enumerate(P):
        if p in V and b - a > 0.05: vmid[i] = lev(a + 0.3 * (b - a), b - 0.3 * (b - a))
    for i, (a, b, p) in enumerate(P):
        d = b - a; r = dict(id=u['id'], corpus=u['corpus'], singer=u['singer'], sex=u['sex'], mode=u['mode'], i=i, ph=p,
                            prev=P[i - 1][2] if i else 'sil', next=P[i + 1][2] if i + 1 < len(P) else 'sil', t0=a, t1=b, dur=d, cls=cls(p))
        r['prev_cls'] = cls(r['prev']); r['next_cls'] = cls(r['next'])
        nt = [q for q in notes if q[0] <= 0.5 * (a + b) < q[1]]; r['note'] = nt[0][2] if nt else np.nan
        m = (pts >= a) & (pts <= b); r['voiced'] = float(np.mean(pf[m] > 0)) if m.sum() >= 2 else np.nan
        vf = pf[m][pf[m] > 0]; r['f0'] = float(np.median(vf)) if len(vf) else np.nan
        r['lev'] = lev(a + 0.2 * d, b - 0.2 * d)
        near = sorted(vmid, key=lambda j: abs(j - i)); r['lev_rel'] = r['lev'] - vmid[near[0]] if near else np.nan
        s = seg(a + 0.2 * d, b - 0.2 * d)
        if len(s) >= 256 and p != 'sil':
            f, Pw = welch(s, sr, nperseg=min(1024, len(s))); df = f[1] - f[0]; tot = Pw.sum() * df
            for k, (lo, hi) in enumerate(BANDS):
                r['b%d' % k] = db(Pw[(f >= lo) & (f < hi)].sum() * df) - db(tot) if hi <= sr / 2 else np.nan
            mm = (f >= 1000) & (f <= min(16000, sr / 2))
            r['centroid'] = float((f[mm] * Pw[mm]).sum() / (Pw[mm].sum() + 1e-30)); r['peak'] = float(f[mm][np.argmax(Pw[mm])])
            if p in V and r['f0'] == r['f0'] and len(s) >= 1024:
                F_ = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; fq = np.fft.rfftfreq(len(s), 1 / sr); f0 = r['f0']
                hk = lambda k: db(F_[(fq > k * f0 * 0.9) & (fq < k * f0 * 1.1)].max()) if ((fq > k * f0 * 0.9) & (fq < k * f0 * 1.1)).any() else np.nan
                r['h1h2'] = hk(1) - hk(2)
        if p != 'sil' and d >= 0.03:
            e0 = env[(et >= a - 0.03) & (et <= a + 0.03)]; e1 = env[(et >= b - 0.03) & (et <= b + 0.03)]
            if len(e0) > 4: r['rise'] = float(np.max(e0[2:] - e0[:-2]))
            if len(e1) > 4: r['fall'] = float(np.max(e1[:-2] - e1[2:])); r['dip'] = float(np.min(e1) - r['lev'])
        if p in V or r['cls'] in ('liquid', 'glide', 'nasal'):
            for q in (0.05, 0.1, 0.2, 0.5, 0.8, 0.9, 0.95):
                r['F2_%02d' % int(q * 100)] = fat(1, a + q * d)
            for q in (0.2, 0.5, 0.8):
                r['F1_%02d' % int(q * 100)] = fat(0, a + q * d); r['F3_%02d' % int(q * 100)] = fat(2, a + q * d)
        if p in V and r['f0'] == r['f0']:
            mv = (pts >= a) & (pts <= b) & (pf > 0); tv, fv = pts[mv], pf[mv]
            ref = 440 * 2 ** ((r['note'] - 69) / 12) if r['note'] == r['note'] else np.median(fv)
            if len(tv) >= 6:
                cv = 1200 * np.log2(fv / ref); r['att'] = float(np.mean(cv[tv < tv[0] + 0.05]))
                mid = (tv > a + 0.25 * d) & (tv < b - 0.25 * d)
                if mid.sum() >= 6: r['drift'] = float(np.polyfit(tv[mid], cv[mid], 1)[0])
                if d >= 0.4 and mid.sum() >= 40:
                    y = cv[mid] - np.polyval(np.polyfit(tv[mid], cv[mid], 2), tv[mid]); Y = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1024))
                    fq = np.fft.rfftfreq(1024, 0.005); band = (fq >= 3) & (fq <= 9)
                    r['vib_rate'] = float(fq[band][np.argmax(Y[band])]); r['vib_ext'] = float(np.sqrt(2) * np.std(y))
        if r['cls'] == 'stop' and r['next'] in V:
            bs = seg(b - 0.004, b + 0.010)
            if len(bs) > 64:
                F_ = np.abs(np.fft.rfft(bs * np.hanning(len(bs)), 4096)) ** 2; fq = np.fft.rfftfreq(4096, 1 / sr)
                ref = db(F_[(fq >= 2000) & (fq < 6000)].sum())
                r['burst_1116'] = db(F_[(fq >= 11000) & (fq < 16000)].sum()) - ref if sr >= 32000 else np.nan
                r['burst_1622'] = db(F_[(fq >= 16000) & (fq < 22000)].sum()) - ref if sr >= 44000 else np.nan
            vv = pts[(pts >= b) & (pts <= b + 0.15) & (pf > 0)]; r['vot'] = float(vv[0] - b) if len(vv) else np.nan
            if i + 1 < len(P) and (i + 1) in vmid: r['clos_lev'] = r['lev'] - vmid[i + 1]
        rows.append(r)
    return rows


US = []


def _work(k):
    return measure(US[k])      # US is inherited by the forked workers (loaders are closures)


if __name__ == '__main__':
    import pandas as pd
    from multiprocessing import Pool
    import d44_corpus as C
    os.makedirs(OUT, exist_ok=True)
    for src in sys.argv[1:]:
        kw = {'limit': int(os.environ.get('LIBRI_N', '1500'))} if src == 'libri' else {}
        us = list(C.utterances(src, **kw)); US[:] = us
        rows = []
        import multiprocessing as mp
        with mp.get_context('fork').Pool(int(os.environ.get('NPROC', '2'))) as pool:
            for j, rs in enumerate(pool.imap(_work, range(len(us)), chunksize=4)):
                rows += rs
                if j % 200 == 0: print(src, j, '/', len(us), flush=True)
        df = pd.DataFrame(rows); name = src.replace(':', '_')
        df.to_parquet(os.path.join(OUT, 'tokens_%s.parquet' % name))
        print(src, 'tokens', len(df), 'utterances', len(us), flush=True)
