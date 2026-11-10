"""K0.2-K0.4 / M17 - jaw, cavity expansion and velum during stop closures, from the USC 75-speaker rtMRI (35 men).

Data: Lim et al. 2021 (figshare 13725546), 2D real-time MRI, 83.28 fps, 84 x 84 pixels of 2.4 mm, with audio. Read speech,
supine (declared bias: Traser et al. 2014). Tokens: vcv1 (aCa / uCu / iCi for p t k b d g, Stimuli.pptx), reps r1 and r2.

Method (measurement conventions, none is a model number):
  * Each man's mean vcv1 image is registered to sub004's (similarity transform + vertical stretch, maximum normalised
    cross-correlation); measurement regions are drawn once on sub004 and mapped to every man (`REF`; overlays checked by eye).
  * Utterances from the audio (100-1000 Hz level, 10 ms; above floor + k x (peak - floor), gaps < g merged, 0.3-2 s long; k in 0.35-0.85 and g 0.15-0.3 s searched for exactly 18, closest to k 0.6); a file
    is used only if it yields exactly 18. Closure = the frames around the level minimum in the middle 20-80 % of the
    utterance that sit below the vowel level minus half the dip depth. V1 = utterance start + 0.08 s to closure - 0.05 s.
  * Jaw, larynx, velum, tongue root: rigid translation of the region's patch from the V1 template (normalised cross-correlation,
    search +-6 px, parabolic sub-pixel), per frame; mm = px x 2.4. Image rows grow downwards: +dy = down.
  * Pharynx width at three levels: along a mapped horizontal line, the longest run of air (below the line's
    air / tissue half-way level), mm.
  * Lip and alveolar gap: same rule along the mapped lip / alveolar columns (air between upper and lower structures).
Outputs per token: values at V1 (mean), early closure (first 2 frames), late closure (last 2 frames before release).
Usage (prototype/): python3 m17_rtmri_body.py  -> ../renders/m17_rtmri_body.json  (needs /home/claude/data/usc75 videos
and the registration file REG, made by the same session's scratch scripts: see research note M17).
"""
import os, sys, json, subprocess, glob
import numpy as np
from scipy import ndimage as nd
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from m11_rtmri_kinematics import frames, VCV1

DATA = '/home/claude/data/usc75'
REG = json.load(open(os.environ.get('M17_REG', os.path.join(HERE, '..', 'renders', 'm17_registration.json'))))
FPS = 65040 / 781; PX = 2.4
REF = dict(jaw=((48, 16), (62, 32)), larynx=((60, 52), (74, 64)), velum=((18, 47), (33, 62)), root=((40, 44), (56, 55)),
           phar=[(42, (46, 64)), (48, (46, 64)), (54, (46, 64))], lips=(19, (30, 44)), alv=(29, (22, 44)))


def tf(s, p):
    A = np.array(REG[s]['A']); off = np.array(REG[s]['off']); return A @ np.array(p, float) + off


def box(s, k):
    (r0, c0), (r1, c1) = REF[k]
    P = np.array([tf(s, p) for p in [(r0, c0), (r0, c1), (r1, c0), (r1, c1)]])
    return int(round(P[:, 0].min())), int(round(P[:, 0].max())), int(round(P[:, 1].min())), int(round(P[:, 1].max()))


def line(s, p0, p1, n=40):
    a, b = tf(s, p0), tf(s, p1); t = np.linspace(0, 1, n)
    return a[None] * (1 - t[:, None]) + b[None] * t[:, None], np.linalg.norm(b - a) / (n - 1) * PX


def air_run(F, pts, step):
    v = np.stack([nd.map_coordinates(f, pts.T, order=1) for f in F])
    th = 0.5 * (np.percentile(v, 5) + np.percentile(v, 95)); out = []
    for row in v:
        a = row < th; best = cur = 0
        for x in a:
            cur = cur + 1 if x else 0; best = max(best, cur)
        out.append(best * step)
    return np.array(out)


def track(F, b, ref_i, rad=6):
    r0, r1, c0, c1 = b; T = F[ref_i, r0:r1, c0:c1]; T = (T - T.mean()) / (T.std() + 1e-9); out = []
    for f in F:
        C = np.full((2 * rad + 1, 2 * rad + 1), -2.0)
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if r0 + dy < 0 or c0 + dx < 0 or r1 + dy > f.shape[0] or c1 + dx > f.shape[1]:
                    continue
                P = f[r0 + dy:r1 + dy, c0 + dx:c1 + dx]; P = (P - P.mean()) / (P.std() + 1e-9)
                C[dy + rad, dx + rad] = (P * T).mean()
        i, j = np.unravel_index(np.argmax(C), C.shape)
        def para(m, z, p):
            d = m - 2 * z + p; return 0.0 if abs(d) < 1e-9 else 0.5 * (m - p) / d
        dy = i - rad + (para(C[i - 1, j], C[i, j], C[i + 1, j]) if 0 < i < 2 * rad else 0)
        dx = j - rad + (para(C[i, j - 1], C[i, j], C[i, j + 1]) if 0 < j < 2 * rad else 0)
        out.append((dy * PX, dx * PX))
    return np.array(out)


def utterances(wav):
    sr, x = wavfile.read(wav); x = x.astype(float)
    y = sosfiltfilt(butter(4, [100, 1000], 'bandpass', fs=sr, output='sos'), x)
    n = int(0.05 * sr); e = np.convolve(y * y, np.ones(n) / n, 'same')[::int(0.01 * sr)]
    L = 10 * np.log10(e + 1.0); fl, pk = np.percentile(L, 20), np.percentile(L, 99)
    best = None
    for frac in np.arange(0.35, 0.86, 0.05):           # threshold search: the setting that yields 18 utterances
        for gap in (15, 20, 25, 30):
            on = L > fl + frac * (pk - fl); segs = []; i = 0
            while i < len(on):
                if on[i]:
                    j = i
                    while j < len(on) and on[j]:
                        j += 1
                    segs.append([i, j]); i = j
                else:
                    i += 1
            m = []
            for g in segs:
                if m and g[0] - m[-1][1] < gap:
                    m[-1][1] = g[1]
                else:
                    m.append(g)
            m = [g for g in m if 30 < g[1] - g[0] < 200]
            if len(m) == 18 and (best is None or abs(frac - 0.6) < abs(best[0] - 0.6)):
                best = (frac, m)
            if best is None and (len(m) > 0):
                last = m
    m = best[1] if best else last
    return L, m


def closure(L, s):
    a, b = s; n = b - a; lo, hi = a + int(0.2 * n), a + int(0.8 * n)
    k = lo + int(np.argmin(L[lo:hi])); v = np.median(L[a + 8:k - 5]) if k - 5 > a + 8 else L[a:k].max()
    th = v - 0.5 * (v - L[k]); c0 = k
    while c0 > a and L[c0 - 1] < th:
        c0 -= 1
    c1 = k
    while c1 < b - 1 and L[c1 + 1] < th:
        c1 += 1
    return c0 * 0.01, (c1 + 1) * 0.01, (a + 8) * 0.01, float(v - L[k])


def measure(s, mp4):
    wav = '/tmp/m17_%s.wav' % s
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-ac', '1', wav], check=True)
    L, segs = utterances(wav)
    if len(segs) != 18:
        return None, len(segs)
    F = frames(mp4); F = nd.gaussian_filter(F, (0, 0.5, 0.5))
    bj, bl, bv, br = box(s, 'jaw'), box(s, 'larynx'), box(s, 'velum'), box(s, 'root')
    ph = [line(s, (r, c0), (r, c1)) for r, (c0, c1) in REF['phar']]
    lp = line(s, (REF['lips'][1][0], REF['lips'][0]), (REF['lips'][1][1], REF['lips'][0]))
    al = line(s, (REF['alv'][1][0], REF['alv'][0]), (REF['alv'][1][1], REF['alv'][0]))
    rows = []
    for tok, sg in zip(VCV1, segs):
        c0, c1, v0, depth = closure(L, sg)
        f_v = np.arange(int(v0 * FPS), max(int(v0 * FPS) + 1, int((c0 - 0.05) * FPS)))
        f_e = np.arange(int(c0 * FPS), int(c0 * FPS) + 2); f_l = np.arange(max(int(c1 * FPS) - 2, int(c0 * FPS)), int(c1 * FPS))
        if len(f_v) < 2 or len(f_l) < 1 or max(f_l[-1], f_e[-1]) >= len(F):
            continue
        idx = np.arange(f_v[0], max(f_e[-1], f_l[-1]) + 1); sub = F[idx]; ri = len(f_v) // 2
        J, Lx, V, Rt = track(sub, bj, ri), track(sub, bl, ri), track(sub, bv, ri), track(sub, br, ri)
        W = [air_run(sub, p, st) for p, st in ph]; LP = air_run(sub, *lp); AL = air_run(sub, *al)
        iv = np.arange(len(f_v)); ie = f_e - idx[0]; il = f_l - idx[0]
        def m3(X):
            X = np.asarray(X)
            return [np.mean(X[iv], 0).tolist(), np.mean(X[ie], 0).tolist(), np.mean(X[il], 0).tolist()]
        rows.append(dict(sub=s, tok=tok, c=tok[2], v=tok[0], t_close=[round(c0, 3), round(c1, 3)],
                         dip_db=round(depth, 1), jaw=m3(J), larynx=m3(Lx), velum=m3(V), root=m3(Rt), phar=[m3(w) for w in W],
                         lips=m3(LP), alv=m3(AL)))
    return rows, 18


if __name__ == '__main__':
    out, skipped = [], []
    for s in sorted(REG):
        for rep in ('r1', 'r2'):
            f = glob.glob('%s/%s/2drt/video/%s_2drt_01_vcv1_%s_video.mp4' % (DATA, s, s, rep))
            if not f:
                continue
            r, n = measure(s, f[0])
            if r is None:
                skipped.append('%s %s (%d utterances)' % (s, rep, n)); print('skip', s, rep, n, flush=True); continue
            out += [dict(x, rep=rep) for x in r]; print(s, rep, len(r), flush=True)
    json.dump(dict(conventions=__doc__.split('Method')[1].split('Usage')[0].strip(), skipped=skipped, tokens=out),
              open(os.path.join(HERE, '..', 'renders', 'm17_rtmri_body.json'), 'w'))
    print('tokens', len(out), 'skipped', len(skipped))
