"""S2w: NAQ vs level in VocalSet male /a/ (long_tones straight + messa di voce), by IAIF (iaif.py, validated in
s2_iaif_validate.py), and the engine through the same pipeline.

Per file: 16 kHz, Praat pitch (60-500 Hz), voiced runs >= 0.3 s, IAIF per run, per-cycle NAQ; cycles binned
in 100 ms frames -> frame median NAQ, frame level (dB re the file's loudest frame; VocalSet is not level-
calibrated, so only level *differences* within a file are used), frame F0. Frames within +-1 semitone of the
run's median F0 only (held notes; drops onsets/glides).
Outputs: per singer, NAQ at the softest / loudest 20 % of frames, slope dNAQ/dB (least squares over the
messa frames), F0 range; same for the engine at 4 / 5.7 / 7 / 10 cmH2O (levels re its 10 cmH2O level).
Usage (from prototype/): python3 s2_vocalset_naq.py
"""
import sys, glob, json, os; sys.path.insert(0, '.')
import numpy as np
from scipy.signal import resample_poly
import parselmouth
import iaif as I

FS = 16000


def analyse_signal(x, fs_in):
    x = resample_poly(np.asarray(x, float), FS, fs_in) if fs_in != FS else np.asarray(x, float)
    x = x / (np.max(np.abs(x)) + 1e-12)
    snd = parselmouth.Sound(x, FS)
    pit = snd.to_pitch(time_step=0.005, pitch_floor=60, pitch_ceiling=500)
    tt = pit.xs(); ff = pit.selected_array['frequency']
    f0s = np.interp(np.arange(len(x)) / FS, tt, ff, left=0, right=0)
    f0s[f0s < 50] = 0
    # voiced runs (gaps of unvoiced frames close the run)
    v = f0s > 0
    edges = np.flatnonzero(np.diff(np.concatenate(([0], v.astype(int), [0]))))
    frames = []
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a < int(0.3 * FS):
            continue
        a2, b2 = a + int(0.05 * FS), b - int(0.05 * FS)
        seg = x[a:b]
        g, dg = I.iaif(seg, FS)
        m = I.pulse_measures(g[a2 - a:b2 - a], FS, f0s[a2:b2])
        if m['n'] < 5:
            continue
        pc = m['per_cycle']
        # cycle times: cumulative periods from a2
        tcy = a2 / FS + np.cumsum(1.0 / pc[:, 2])
        fmed = np.median(f0s[a2:b2])
        for t0 in np.arange(a2 / FS, b2 / FS - 0.1, 0.1):
            sel = (tcy >= t0) & (tcy < t0 + 0.1)
            if sel.sum() < 4:
                continue
            fr = np.median(pc[sel, 2])
            if abs(12 * np.log2(fr / fmed)) > 1.0:
                continue
            i0, i1 = int(t0 * FS), int((t0 + 0.1) * FS)
            lev = 10 * np.log10(np.mean(x[i0:i1] ** 2) + 1e-20)
            frames.append((t0, lev, float(np.median(pc[sel, 0])), float(np.median(pc[sel, 1])), fr))
    return np.array(frames)


def summarise(fr):
    lev = fr[:, 1] - fr[:, 1].max()
    o = np.argsort(lev); k = max(1, len(o) // 5)
    soft = o[:k]; loud = o[-k:]
    sl = np.polyfit(lev, fr[:, 2], 1)[0] if np.ptp(lev) > 3 else np.nan
    return dict(n_frames=len(fr), level_range_dB=round(float(np.ptp(lev)), 1),
                naq_soft=round(float(np.median(fr[soft, 2])), 3), naq_loud=round(float(np.median(fr[loud, 2])), 3),
                lev_soft=round(float(np.median(lev[soft])), 1), lev_loud=round(float(np.median(lev[loud])), 1),
                naq_all=round(float(np.median(fr[:, 2])), 3), slope_per_dB=round(float(sl), 4),
                clq=round(float(np.median(fr[:, 3])), 3),
                f0=[round(float(np.percentile(fr[:, 4], 10)), 1), round(float(np.percentile(fr[:, 4], 90)), 1)])


def vocalset():
    import wave
    res = {}
    for f in sorted(glob.glob('refs/vocalset/male*/long_tones/*/*_a.wav')):
        with wave.open(f) as w:
            fs = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
            raw = w.readframes(w.getnframes())
        x = np.frombuffer(raw, dtype={2: np.int16, 4: np.int32}[sw]).astype(float)
        if ch > 1:
            x = x.reshape(-1, ch).mean(axis=1)
        fr = analyse_signal(x, fs)
        key = os.path.basename(f)[:-4]
        if len(fr) < 5:
            print(key, 'too few frames'); continue
        res[key] = summarise(fr); res[key]['frames'] = fr[:, 1:].round(4).tolist()
        r = res[key]
        print(f'{key:22s} frames {r["n_frames"]:4d} range {r["level_range_dB"]:5.1f} dB | NAQ soft {r["naq_soft"]:.3f} ({r["lev_soft"]:5.1f} dB) loud {r["naq_loud"]:.3f} ({r["lev_loud"]:5.1f}) | slope {r["slope_per_dB"]:+.4f}/dB | ClQ {r["clq"]:.2f} | F0 {r["f0"]}', flush=True)
    return res


def engine():
    import s2_suite as T, phys_glottis as G, singer as S
    rows = {}; allfr = []
    for P in (4.0, 5.7, 7.0, 10.0):
        n = int(1.0 * T.FS); ta = float(S.ta_of(P))
        (y, Ug, Ag, Ps, c1, c2), ach = T.sim(P * G.CMH2O * T.ramp(n), 0.3, dict(LCA=0.5, IA=0.5, PCA=0.0, TA=ta))
        rad = resample_poly(y[int(0.3 * T.FS):], 40, 441)
        lev = 10 * np.log10(np.mean(rad ** 2))
        fr = analyse_signal(rad, FS)          # normalises internally: level from the raw signal instead
        rows[str(P)] = dict(level_dB=round(float(lev), 1), naq=round(float(np.median(fr[:, 2])), 3),
                            clq=round(float(np.median(fr[:, 3])), 3), f0=round(float(np.median(fr[:, 4])), 1))
    top = rows['10.0']['level_dB']
    for k in rows:
        rows[k]['level_re_10'] = round(rows[k]['level_dB'] - top, 1)
        print('engine', k, rows[k], flush=True)
    lv = np.array([rows[k]['level_re_10'] for k in rows]); nq = np.array([rows[k]['naq'] for k in rows])
    rows['slope_per_dB'] = round(float(np.polyfit(lv, nq, 1)[0]), 4)
    print('engine slope', rows['slope_per_dB'])
    return rows


def low_f0_summary(R, f_lo=100.0, f_hi=180.0):
    """S2w comparison set: only frames at F0 f_lo..f_hi (the engine's range); per file soft/loud quarter NAQ,
    slope over files with > 10 dB range, and NAQ pooled by level re each file's loudest low-note frame"""
    out = {}; soft = []; loud = []; slopes = []; allf = []
    for k, r in R['vocalset'].items():
        fr = np.array(r['frames'])                        # level, NAQ, ClQ, F0
        m = (fr[:, 3] >= f_lo) & (fr[:, 3] <= f_hi)
        if m.sum() < 8:
            continue
        f = fr[m]; lev = f[:, 0] - f[:, 0].max()
        o = np.argsort(lev); q = max(2, len(o) // 4)
        sq = float(np.median(f[o[:q], 1])); lq = float(np.median(f[o[-q:], 1]))
        sl = float(np.polyfit(lev, f[:, 1], 1)[0]) if np.ptp(lev) > 6 else float('nan')
        out[k] = dict(n=int(m.sum()), range_dB=round(float(np.ptp(lev)), 1), naq_soft=round(sq, 3),
                      naq_loud=round(lq, 3), slope_per_dB=round(sl, 4), f0=round(float(np.median(f[:, 3])), 1),
                      clq=round(float(np.median(f[:, 2])), 2))
        soft.append(sq); loud.append(lq); allf.append(np.c_[lev, f[:, 1]])
        if np.ptp(lev) > 10:
            slopes.append(sl)
    A = np.vstack(allf); pooled = {}
    for lo, hi in ((-30, -20), (-20, -15), (-15, -10), (-10, -5), (-5, 0.1)):
        s = (A[:, 0] >= lo) & (A[:, 0] < hi)
        pooled[f'{lo}..{int(hi)}'] = dict(n=int(s.sum()), naq=round(float(np.median(A[s, 1])), 3))
    summ = dict(files=out, naq_soft_median=round(float(np.median(soft)), 3),
                naq_soft_iqr=np.round(np.percentile(soft, [25, 75]), 3).tolist(),
                naq_loud_median=round(float(np.median(loud)), 3),
                naq_loud_iqr=np.round(np.percentile(loud, [25, 75]), 3).tolist(),
                slope_median=round(float(np.median(slopes)), 4), pooled_by_level=pooled)
    print(json.dumps({k: v for k, v in summ.items() if k != 'files'}))
    return summ


if __name__ == '__main__':
    R = dict(vocalset=vocalset(), engine=engine())
    R['vocalset_lowF0_summary'] = low_f0_summary(R)
    json.dump(R, open('../renders/s2w_vocalset_naq.json', 'w'), indent=1)
