"""M18 validation: larynx height vs sung pitch (USC 75 'postures' list: "Sing 'la' at your highest note" then "... lowest
note"). The larynx rises with pitch in untrained and most trained singers (Shipp 1975; Sundberg 1987, summary): if the
larynx patch tracker is valid, frames at the man's highest sung pitch show the larynx higher (dy < 0) than at his lowest.
F0: autocorrelation, 2048-sample windows, 10 ms hop, voiced if r(T0) > 0.5 r(0), 60-700 Hz. Only the last 45 % of the
file (the two sung notes come last) is used; top / bottom 25 % of voiced F0 there = "high" / "low".
Usage (prototype/): python3 m18_larynx_pitch.py [sub ...]  -> ../renders/m18_larynx_pitch.json"""
import os, sys, json, subprocess, warnings
import numpy as np
from scipy.io import wavfile
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import m18_rtmri_edges as E
warnings.filterwarnings('ignore')
RAD = 12          # search radius (px): sung high vs low moves the larynx > 6 px (seen on sub004's frames)


def f0_track(x, sr):
    hop = int(0.01 * sr); N = 2048; lo, hi = int(sr / 700), int(sr / 60); out = []
    for i in range(0, len(x) - N, hop):
        w = x[i:i + N] * np.hanning(N); r = np.correlate(w, w, 'full')[N - 1:]
        k = lo + int(np.argmax(r[lo:hi]))
        out.append(sr / k if r[0] > 0 and r[k] > 0.5 * r[0] else np.nan)
    return np.array(out)


def one(s, rep):
    f = '%s/%s/2drt/video/%s_2drt_11_postures_%s_video.mp4' % (E.DATA, s, s, rep)
    if not os.path.exists(f):
        return None
    wav = '/tmp/m18p_%d.wav' % os.getpid()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', wav], check=True)
    sr, x = wavfile.read(wav); x = x.astype(float); F0 = f0_track(x, sr)
    t = np.arange(len(F0)) * 0.01; keep = (t > 0.55 * t[-1]) & np.isfinite(F0)
    if keep.sum() < 40:
        return dict(sub=s, rep=rep, err='too few voiced frames %d' % keep.sum())
    v = F0[keep]; hi_t = t[keep][v >= np.percentile(v, 75)]; lo_t = t[keep][v <= np.percentile(v, 25)]
    F = nd.gaussian_filter(E.frames(f), (0, 0.7, 0.7)); sh = E.shift_to(s, F.mean(0))
    fr = lambda ts: np.unique(np.clip((ts * E.FPS).astype(int), 0, len(F) - 1))
    fh, fl = fr(hi_t), fr(lo_t); ref = int(np.median(np.r_[fh, fl]))
    (r0, c0), (r1, c1) = E.PATCH['larynx']
    Q = np.array([E.tf(s, q, sh) for q in [(r0, c0), (r0, c1), (r1, c0), (r1, c1)]])
    b = int(round(Q[:, 0].min())), int(round(Q[:, 0].max())), int(round(Q[:, 1].min())), int(round(Q[:, 1].max()))
    idx = np.r_[fh, fl]; P = np.full((len(F), 2), np.nan)
    P[idx] = E.M17.track(F[idx], b, int(np.argmin(np.abs(idx - ref))), rad=RAD)
    return dict(sub=s, rep=rep, f0_high=float(np.median(v[v >= np.percentile(v, 75)])),
                f0_low=float(np.median(v[v <= np.percentile(v, 25)])), larynx_dy_high=float(np.mean(P[fh, 0])),
                larynx_dy_low=float(np.mean(P[fl, 0])), at_limit=float(np.mean(np.abs(P[idx, 0]) >= RAD * E.PX - 1e-6)), rise_mm=float(np.mean(P[fl, 0]) - np.mean(P[fh, 0])),
                n_high=int(len(fh)), n_low=int(len(fl)))


if __name__ == '__main__':
    subs = sys.argv[1:] or sorted(E.REG); out = []
    for s in subs:
        for rep in ('r1', 'r2'):
            r = one(s, rep)
            if r:
                out.append(r); print(r, flush=True)
    json.dump(out, open(os.path.join(HERE, '..', 'renders', 'm18_larynx_pitch.json'), 'w'), indent=0)
