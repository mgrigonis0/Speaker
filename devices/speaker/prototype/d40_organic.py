"""d40: what makes sung vowels organic? One profile, measured the same way on the NUS-48E singers and on our renders.
Per sung vowel >= 0.30 s (its middle: 15 % trimmed at both ends), 5 ms frames:
  pitch (Praat cc, cents re the vowel's median):
    vib_ext   vibrato half extent, cents (4-8 Hz band, rms x sqrt 2)       vib_rate  its peak rate, Hz (vowels >= 0.6 s)
    drift     slow wander < 3 Hz, sd cents (the vowel's straight-line trend removed)   trend  that trend, cents / s
    flut      fast wobble 9-20 Hz, sd cents
    on_dev    pitch over the first 40 ms re the median, cents (approach / scoop)      off_dev  the last 40 ms
  loudness (rms dB, 5 ms):
    a_slope   straight-line slope, dB / s       a_curv  middle minus the mean of the ends, dB (swell > 0, sag < 0)
    am_vib    amplitude modulation in the 4-8 Hz band, rms dB (vibrato-coupled AM)  a_flut  9-20 Hz rms dB
  voice quality:
    tilt      level 1.5-5 kHz re 0-1.5 kHz, dB      tilt_sd  its sd across 20 ms frames, dB
    hnr       Praat harmonicity (cc), dB
  across a phrase (vowels of one line / one NUS file in order; >= 4 vowels):
    lev_sd    sd of the vowels' levels, dB      r_pitch_lev  correlation of the vowels' pitch and level (louder high notes)
    r_pitch_tilt  correlation of pitch and tilt (brighter high notes)
    python3 d40_organic.py nus [M|F]               -> research/runs/d40/organic_nus_<M|F>.json + summary
    python3 d40_organic.py ours TAG                -> renders/asr/TAG/*.wav (vowels from the plan, today's settings)
    python3 d40_organic.py compare A.json B.json"""
import os, sys, glob, json, numpy as np
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'research', 'runs', 'd40')
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
FR = 200.0   # frames / s


def _bp(x, lo, hi):
    ny = FR / 2
    if hi is None: s = butter(2, lo / ny, 'hp', output='sos')
    elif lo is None: s = butter(2, hi / ny, 'lp', output='sos')
    else: s = butter(2, [lo / ny, hi / ny], 'bp', output='sos')
    return sosfiltfilt(s, x) if len(x) > 30 else np.zeros_like(x)


def vowel(snd, x, sr, a, b, pitch):
    """one vowel's profile; snd = parselmouth.Sound of the whole file, pitch = its PitchCC (5 ms)"""
    d = b - a; a2, b2 = a + 0.15 * d, b - 0.15 * d
    t = np.arange(a2, b2, 1 / FR)
    if len(t) < 40: return None
    f = np.array([pitch.get_value_at_time(q) for q in t], float)
    if np.mean(np.isfinite(f) & (f > 0)) < 0.9: return None
    f = np.where(np.isfinite(f) & (f > 0), f, np.nan); f = np.interp(t, t[np.isfinite(f)], f[np.isfinite(f)])
    c = 1200 * np.log2(f / np.median(f))
    fit = np.polyfit(t - t[0], c, 1); res = c - np.polyval(fit, t - t[0])
    r = dict(dur=d, trend=fit[0], drift=np.std(_bp(res, None, 3.0)), flut=np.std(_bp(res, 9.0, 20.0)))
    vb = _bp(res, 4.0, 8.0); r['vib_ext'] = np.sqrt(2) * np.std(vb)
    if d >= 0.6:
        sp = np.abs(np.fft.rfft(res * np.hanning(len(res)), 4096)); fq = np.fft.rfftfreq(4096, 1 / FR); m = (fq >= 3.5) & (fq <= 8.5)
        r['vib_rate'] = fq[m][np.argmax(sp[m])]
    n40 = int(0.04 * FR); r['on_dev'] = np.mean(c[:n40]); r['off_dev'] = np.mean(c[-n40:])
    # loudness, 5 ms frames of 20 ms windows
    hop = int(sr / FR); w = int(0.02 * sr)
    i0 = int(a2 * sr)
    L = np.array([10 * np.log10(np.mean(x[i0 + k * hop: i0 + k * hop + w] ** 2) + 1e-12) for k in range(len(t))])
    lf = np.polyfit(t - t[0], L, 1); r['a_slope'] = lf[0]
    q = max(len(L) // 5, 1); r['a_curv'] = np.mean(L[2 * q:3 * q]) - 0.5 * (np.mean(L[:q]) + np.mean(L[-q:]))
    lr = L - np.polyval(lf, t - t[0]); r['am_vib'] = np.std(_bp(lr, 4.0, 8.0)); r['a_flut'] = np.std(_bp(lr, 9.0, 20.0))
    r['level'] = float(np.mean(L)); r['pitch'] = float(np.median(f))
    # tilt per 20 ms frame
    seg = x[int(a2 * sr):int(b2 * sr)]
    hb = sosfiltfilt(butter(4, [1500, min(5000, 0.45 * sr)], 'bp', fs=sr, output='sos'), seg)
    lb = sosfiltfilt(butter(4, 1500, 'lp', fs=sr, output='sos'), seg)
    tl = np.array([10 * np.log10((np.mean(hb[k:k + w] ** 2) + 1e-14) / (np.mean(lb[k:k + w] ** 2) + 1e-14)) for k in range(0, len(seg) - w, w)])
    r['tilt'] = float(np.mean(tl)); r['tilt_sd'] = float(np.std(tl)) if len(tl) > 2 else np.nan
    try:
        import parselmouth
        h = parselmouth.Sound(seg, sr).to_harmonicity_cc(time_step=0.01, minimum_pitch=70)
        hv = h.values[0]; hv = hv[hv > -100]; r['hnr'] = float(np.median(hv)) if len(hv) else np.nan
    except Exception: r['hnr'] = np.nan
    return r


def phrase(rows):
    if len(rows) < 4: return {}
    p = np.log2([r['pitch'] for r in rows]); l = np.array([r['level'] for r in rows]); tl = np.array([r['tilt'] for r in rows])
    ok = np.std(p) > 0.02
    return dict(lev_sd=float(np.std(l)), r_pitch_lev=float(np.corrcoef(p, l)[0, 1]) if ok else np.nan,
                r_pitch_tilt=float(np.corrcoef(p, tl)[0, 1]) if ok else np.nan)


def prep(x, sr):
    import parselmouth
    x = x / (np.abs(x).max() + 1e-9); snd = parselmouth.Sound(x, sr)
    return x, snd, snd.to_pitch_cc(time_step=1 / FR, pitch_floor=70, pitch_ceiling=1100)


def file_profile(x, sr, spans, pre=None):
    x, snd, pitch = pre if pre is not None else prep(x, sr)
    rows = [r for r in (vowel(snd, x, sr, a, b, pitch) for a, b in spans if b - a >= 0.30) if r]
    return rows, phrase(rows)


def nus(sex='M'):
    import atlas as AT
    from scipy.io import wavfile
    V_, P_ = [], []
    for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
        if (os.path.basename(lab).split('_')[0] in AT.MEN) != (sex == 'M'): continue
        sr, x = wavfile.read('/home/claude/data/nus_wav/' + os.path.basename(lab)[:-4] + '.wav'); x = x.astype(float)
        x = x.mean(1) if x.ndim > 1 else x
        P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
        pre = prep(x, sr)
        # phrases: runs of labels between pauses >= 0.3 s
        cur = []
        for a, b, p in P + [(0, 1e9, 'sil')]:
            if p in ('sil', 'sp') and b - a >= 0.3:
                if cur:
                    rows, ph = file_profile(x, sr, cur, pre); V_ += rows
                    if ph: P_.append(ph)
                cur = []
            elif p in V: cur.append((a, b))
        print(os.path.basename(lab), len(V_), flush=True, file=sys.stderr)
    return V_, P_


def ours(tag):
    sys.path.insert(0, HERE); os.environ.setdefault('SUITE_SET', '3')
    import cfg, lyrics as LY, score as SC, asr_suite as S
    from scipy.io import wavfile
    V_, P_ = [], []
    for f in sorted(glob.glob(os.path.join(HERE, '..', 'renders', 'asr', tag, '*.wav'))):
        k = os.path.basename(f)[:-4]
        if k not in S.SUITE: continue
        sr, x = wavfile.read(f); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
        T_, N_ = S.SUITE[k]; sh = float(os.environ.get('SUITE_SHIFT', '0'))
        notes, vt, ev, Tend = SC.timeline(LY.parse(T_, [(m + sh, d) for m, d in N_]))
        # one span per sung vowel: from its target time to the next consonant event (a diphthong's second target falls
        # inside the span and is skipped), as the NUS label spans a whole vowel
        spans = []
        for tv, v in vt:
            if spans and tv < spans[-1][1] - 1e-6: continue
            nxt = min([e[2] for e in ev if e[2] > tv + 0.02] + [Tend])
            spans.append((tv, nxt))
        rows, ph = file_profile(x, sr, spans); V_ += rows
        if ph: P_.append(ph)
    return V_, P_


KEYS = ['vib_ext', 'vib_rate', 'drift', 'trend', 'flut', 'on_dev', 'off_dev', 'a_slope', 'a_curv', 'am_vib', 'a_flut',
        'tilt', 'tilt_sd', 'hnr']
PK = ['lev_sd', 'r_pitch_lev', 'r_pitch_tilt']


def summary(V_, P_):
    s = {'n_vowels': len(V_), 'n_phrases': len(P_)}
    for k in KEYS:
        v = np.array([r.get(k, np.nan) for r in V_], float); v = v[np.isfinite(v)]
        if len(v): s[k] = [float(np.median(v)), float(np.percentile(v, 25)), float(np.percentile(v, 75)), len(v)]
    for k in PK:
        v = np.array([r.get(k, np.nan) for r in P_], float); v = v[np.isfinite(v)]
        if len(v): s[k] = [float(np.median(v)), float(np.percentile(v, 25)), float(np.percentile(v, 75)), len(v)]
    return s


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == 'compare':
        A = json.load(open(sys.argv[2])); B = json.load(open(sys.argv[3]))
        print('%-13s %-28s %-28s' % ('', os.path.basename(sys.argv[2]), os.path.basename(sys.argv[3])))
        for k in KEYS + PK:
            if k in A and k in B:
                print('%-13s %7.2f [%6.2f %6.2f] n%-5d %7.2f [%6.2f %6.2f] n%d' % (k, *A[k][:3], A[k][3], *B[k][:3], B[k][3]))
    else:
        V_, P_ = nus(sys.argv[2] if len(sys.argv) > 2 else 'M') if sys.argv[1] == 'nus' else ours(sys.argv[2])
        name = ('organic_nus_%s' % (sys.argv[2] if len(sys.argv) > 2 else 'M')) if sys.argv[1] == 'nus' else 'organic_ours_%s%s' % (sys.argv[2], os.environ.get('ORG_SUFFIX', ''))
        s = summary(V_, P_); json.dump(s, open(os.path.join(OUT, name + '.json'), 'w'), indent=1)
        json.dump([{k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in r.items()} for r in V_], open(os.path.join(OUT, name + '_rows.json'), 'w'))
        print(json.dumps(s, indent=0)[:2000])
