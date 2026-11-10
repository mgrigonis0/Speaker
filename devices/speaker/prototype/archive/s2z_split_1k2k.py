"""S2z: the /a/ 1-2 kHz excess, split into source and tract. Same IAIF pipeline (iaif.py) on VocalSet male /a/
low-note frames (F0 100-180 Hz, straight long tones) and on the engine's /a/ (first phrase note, or a steady sim):
band levels re 80-1000 Hz of (1) the radiated sound, (2) the IAIF glottal flow derivative (source + lip radiation),
(3) their difference (= vocal tract). Also Praat formants F1-F3 with bandwidths.
Usage (from prototype/): python3 s2z_split_1k2k.py [engine wav]"""
import sys, glob, json, wave; sys.path.insert(0, '.')
import numpy as np, parselmouth
from scipy.signal import resample_poly
import iaif as I
FS = 16000
B = [(1000, 2000), (2000, 3500), (3500, 5000), (5000, 6600), (6600, 8000)]


def rd(f):
    w = wave.open(f); fs = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
    x = np.frombuffer(w.readframes(w.getnframes()), {2: np.int16, 4: np.int32}[sw]).astype(float)
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    return x / np.max(np.abs(x)), fs


def bands(x, fs):
    n = 2048; w = np.hanning(n); S = 0
    for i in range(0, len(x) - n, n // 2):
        S = S + np.abs(np.fft.rfft(x[i:i + n] * w)) ** 2
    f = np.fft.rfftfreq(n, 1 / fs); ref = S[(f > 80) & (f < 1000)].sum()
    return [10 * np.log10(S[(f >= a) & (f < b)].sum() / ref) for a, b in B]


def formants(x, fs):
    snd = parselmouth.Sound(x, fs)
    fo = snd.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5000, window_length=0.03)
    t = np.arange(0.05, snd.duration - 0.05, 0.01); r = []
    for k in (1, 2, 3):
        F = [fo.get_value_at_time(k, ti) for ti in t]; Bw = [fo.get_bandwidth_at_time(k, ti) for ti in t]
        r += [float(np.nanmedian(F)), float(np.nanmedian(Bw))]
    return r


def analyse(seg, fs):
    x = resample_poly(seg, FS, fs) if fs != FS else seg
    g, dg = I.iaif(x, FS)
    rad = bands(x, FS); src = bands(np.diff(g, prepend=g[0]) * FS, FS)
    return np.array(rad), np.array(src), np.array(rad) - np.array(src), np.array(formants(x, FS))


def vocalset():
    R = []
    for f in sorted(glob.glob('refs/vocalset/male*/long_tones/straight/*_a.wav')):
        x, fs = rd(f); snd = parselmouth.Sound(x, fs)
        p = snd.to_pitch(time_step=0.05, pitch_floor=60, pitch_ceiling=500)
        sel = [ti for ti, fi in zip(p.xs(), p.selected_array['frequency']) if 100 <= fi <= 180]
        if len(sel) < 10: continue
        # longest contiguous low-note run
        runs = []; cur = [sel[0]]
        for a, b in zip(sel[:-1], sel[1:]):
            if b - a < 0.06: cur.append(b)
            else: runs.append(cur); cur = [b]
        runs.append(cur); run = max(runs, key=len)
        seg = x[int(run[0] * fs):int(run[-1] * fs)]
        if len(seg) < 0.5 * fs: continue
        R.append((f.split('/')[-1],) + analyse(seg, fs))
    return R


if __name__ == '__main__':
    V = vocalset()
    rad = np.array([r[1] for r in V]); src = np.array([r[2] for r in V]); tr = np.array([r[3] for r in V]); fm = np.array([r[4] for r in V])
    out = dict(n=len(V), bands=B, vocalset=dict(radiated=np.median(rad, 0).round(1).tolist(), source=np.median(src, 0).round(1).tolist(),
               tract=np.median(tr, 0).round(1).tolist(), formants=np.median(fm, 0).round(0).tolist(),
               formants_iqr=np.percentile(fm, [25, 75], 0).round(0).tolist()))
    for f in sys.argv[1:]:
        x, fs = rd(f); seg = x[int(0.2 * fs):int(0.8 * fs)]
        r = analyse(seg, fs)
        out[f] = dict(radiated=r[0].round(1).tolist(), source=r[1].round(1).tolist(), tract=r[2].round(1).tolist(), formants=r[3].round(0).tolist())
    print(json.dumps(out, indent=0))
    json.dump(out, open('../renders/s2z_split_1k2k.json', 'w'), indent=1)
