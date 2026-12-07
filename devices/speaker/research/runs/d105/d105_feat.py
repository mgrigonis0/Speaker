"""d105 features, per aligned take (after d105_align.py), phrase by phrase, kept over time (no averaging):
  S   1/12-octave band levels 80 Hz-11 kHz, every 5 ms (1024-point window), dB re the phrase level (95th percentile of
      the frame totals)
  f0  Hz every 5 ms (Praat autocorrelation; 0 = unvoiced)
  H   levels of partials 1-30, dB re the frame's strongest partial, every 10 ms (2048-point window, peak near k*f0)
  N   noise between partials by octave band (125 Hz-8 kHz), dB re the partials in that band, every 10 ms
    python3 -I d105_feat.py [ONLY]  -> /home/claude/data/d105/<take>_feat.npz"""
import os, sys, json, glob
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
SR = 44100; F12 = 80 * 2 ** (np.arange(0, np.log2(11000 / 80) * 12 + 1) / 12); OCT = 125 * 2 ** np.arange(7)
D = '/home/claude/data/d105/'


def band(P, fr, cents, w):
    df = fr[1] - fr[0]; out = []
    for c in cents:
        lo, hi = c * 2 ** (-w / 2), c * 2 ** (w / 2); m = (fr >= lo) & (fr < hi)
        dens = P[..., m].mean(-1) if m.any() else P[..., int(np.argmin(np.abs(fr - c)))]
        out.append(dens * (hi - lo) / df)
    return np.array(out).T


def frames(y, win, hop):
    y = np.r_[np.zeros(win // 2), y, np.zeros(win // 2)]; n = 1 + (len(y) - win) // hop
    return np.lib.stride_tricks.as_strided(y, (n, win), (y.strides[0] * hop, y.strides[0])) * np.hanning(win)


def feats(y):
    import parselmouth
    P = np.abs(np.fft.rfft(frames(y, 1024, 220), axis=1)) ** 2; fr = np.fft.rfftfreq(1024, 1 / SR)
    S = 10 * np.log10(band(P, fr, F12, 1 / 12) + 1e-12)
    tot = 10 * np.log10((10 ** (S / 10)).sum(1) + 1e-12); S = S - np.percentile(tot, 95)
    p = parselmouth.Sound(y, SR).to_pitch_ac(time_step=220 / SR, pitch_floor=65, pitch_ceiling=1100)
    f0 = np.interp(np.arange(len(S)) * 220 / SR, p.xs(), p.selected_array['frequency'], left=0, right=0)
    f0[np.interp(np.arange(len(S)) * 220 / SR, p.xs(), (p.selected_array['frequency'] > 0).astype(float), left=0, right=0) < 0.99] = 0
    X = np.abs(np.fft.rfft(frames(y, 2048, 441), axis=1)) ** 2; fx = np.fft.rfftfreq(2048, 1 / SR); df = fx[1]
    H = np.full((len(X), 30), np.nan, np.float32); N = np.full((len(X), len(OCT)), np.nan, np.float32)
    for i in range(len(X)):
        f = f0[min(2 * i, len(f0) - 1)]
        if f <= 0: continue
        k = np.arange(1, 31); fk = k * f; ok = fk < 11000
        hb = np.round(fk[ok] / df).astype(int); w = max(1, int(0.15 * f / df))
        amp = np.array([X[i, max(b - w, 0):b + w + 1].max() for b in hb]); H[i, :ok.sum()] = 10 * np.log10(amp + 1e-20)
        hm = np.zeros(len(fx), bool)
        for b in hb: hm[max(b - w, 0):b + w + 1] = True
        for j, c in enumerate(OCT):
            m = (fx >= c / np.sqrt(2)) & (fx < c * np.sqrt(2))
            if (m & hm).any() and (m & ~hm).any():
                N[i, j] = 10 * np.log10(X[i, m & ~hm].mean() / X[i, m & hm].mean() + 1e-20)
    H = H - np.nanmax(H, 1, keepdims=True)
    return S.astype(np.float16), f0.astype(np.float32), H.astype(np.float16), N.astype(np.float16)


def run(fj):
    fo = fj.replace('.json', '_feat.npz')
    if os.path.exists(fo): return
    d = json.load(open(fj)); sr, x = wavfile.read(d['take']['f']); x = x.astype(float); x = x if x.ndim == 1 else x.mean(1)
    x = resample_poly(x, SR, sr) if sr != SR else x; x /= np.abs(x).max() + 1e-9
    out = {}
    for k, p in enumerate(d['phrases']):
        y = x[int(p['t0'] * SR):int(p['t1'] * SR)]
        S, f0, H, N = feats(y); out['S%d' % k] = S; out['f%d' % k] = f0; out['H%d' % k] = H; out['N%d' % k] = N
    np.savez_compressed(fo, **out); print(os.path.basename(fo), len(d['phrases']), flush=True)


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else ''
    for fj in sorted(glob.glob(D + '*.json')):
        if only in os.path.basename(fj): run(fj)
