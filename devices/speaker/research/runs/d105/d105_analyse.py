"""d105 analysis: how real voices behave, per sound and situation, over time (RULEBOOK: analyse sound over time).
Every measure is taken per event on aligned singing (d105_align.py + d105_feat.py), kept as a distribution, and
summarised per singer first (so a singer with many takes counts once), then across singers (median and range).
    python3 -I d105_analyse.py  -> events.pkl (every event), res.json (summaries)
Landmarks are acoustic, the phoneme labels only say what the event is:
  vowel entry   the steepest rise of the 0.5-4 kHz level near the vowel's start (the mouth opening into it)
  vowel exit    the steepest fall of that level near the next sound's start (or the voice's end before a pause)
  held level    each 1/12-octave band's median over the vowel from entry + 80 ms to exit - 80 ms"""
import os, json, glob, pickle
import numpy as np
D = '/home/claude/data/d105/'; HERE = os.path.dirname(os.path.abspath(__file__))
HOP = 220 / 44100; F12 = 80 * 2 ** (np.arange(0, np.log2(11000 / 80) * 12 + 1) / 12)
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
CLS = dict(P='stop-', T='stop-', K='stop-', B='stop+', D='stop+', G='stop+', CH='affr', JH='affr', F='fric-', TH='fric-',
           S='fric-', SH='fric-', HH='h', V='fric+', DH='fric+', Z='fric+', ZH='fric+', M='nasal', N='nasal', NG='nasal',
           L='liquid', R='liquid', W='glide', Y='glide')
MID = (F12 >= 500) & (F12 <= 4000)


def group(take):
    s = take['singer']
    if s == '4F' or s.startswith('female'): return 'woman'
    return 'man'


def lvl(S, m=None):
    X = S if m is None else S[:, m]
    return 10 * np.log10((10 ** (X.astype(float) / 10)).sum(1) + 1e-12)


def steepest(curve, i0, i1, sign):
    i0, i1 = max(i0, 2), min(i1, len(curve) - 3)
    if i1 <= i0: return None
    sm = np.convolve(curve, np.ones(3) / 3, 'same'); dv = sm[i0 + 2:i1 + 2] - sm[i0 - 2:i1 - 2]
    k = int(np.argmax(sign * dv)); return i0 + k if sign * dv[k] > 3 else None


def cents(f):
    return 1200 * np.log2(f / 440.0)


def vibrato(f0):
    """rate (Hz), extent (cents, peak to peak), from 5 ms f0 of a held part (all voiced)"""
    c = cents(f0); n = len(c)
    if n < 80: return None
    tr = np.convolve(c, np.ones(41) / 41, 'same'); d = (c - tr)[20:-20]
    if len(d) < 60: return None
    sp = np.abs(np.fft.rfft(d * np.hanning(len(d)), 4096)); fr = np.fft.rfftfreq(4096, HOP); m = (fr >= 3) & (fr <= 9)
    return float(fr[m][np.argmax(sp[m])]), float(2 * np.sqrt(2) * d.std())


def envelope(Hs, fs):
    """the resonance envelope: partial levels (dB re the strongest) placed at k*f0, read on the 1/12-octave grid, median
    over the frames; NaN below the first partial and above the last"""
    rows = []
    for h, f in zip(Hs, fs):
        if f <= 0 or np.isnan(h).all(): continue
        k = np.arange(1, 31); ok = ~np.isnan(h)
        x = np.log2(k[ok] * f); rows.append(np.interp(np.log2(F12), x, h[ok], left=np.nan, right=np.nan))
    return np.nanmedian(rows, 0) if rows else np.full(len(F12), np.nan)


def pitch_shape(fv):
    """the note's pitch over time: trend (vibrato removed) and vibrato envelope"""
    from scipy.signal import hilbert
    c = cents(fv); n = len(c); w = 39
    pad = np.r_[c[w // 2:0:-1], c, c[-2:-w // 2 - 2:-1]]; tr = np.convolve(pad, np.ones(w) / w, 'valid')[:n]
    osc = c - tr; sp = np.fft.rfft(osc); fr = np.fft.rfftfreq(n, HOP); sp[(fr < 3.5) | (fr > 8)] = 0
    env = 2 * np.abs(hilbert(np.fft.irfft(sp, n)))          # peak to peak, cents
    med = np.median(tr[n // 4:3 * n // 4]); full = np.median(env[n // 2:])
    out = dict(f0_start=float(tr[min(8, n - 1)] - med), f0_end=float(tr[max(n - 9, 0)] - med), vib_pp=float(full))
    k = np.where(np.abs(tr - med) <= 20)[0]; out['settle_s'] = float(k[0] * HOP) if len(k) else None
    if full >= 30:
        on = np.where(env >= 0.5 * full)[0]; out['vib_onset'] = float(on[0] * HOP) if len(on) else None
    else:
        out['vib_onset'] = None
    out['f0_trend'] = (tr - med)[::4].astype(np.float16)
    return out


def events():
    E = []
    for fj in sorted(glob.glob(D + '*.json')):
        ff = fj.replace('.json', '_feat.npz')
        if not os.path.exists(ff): continue
        d = json.load(open(fj)); X = np.load(ff); tk = d['take']; g = group(tk)
        for k, p in enumerate(d['phrases']):
            S = X['S%d' % k].astype(np.float32); f0 = X['f%d' % k]; H = X['H%d' % k].astype(np.float32); N = X['N%d' % k].astype(np.float32)
            ph = p['ph']; t0 = p['t0']; idx = lambda t: int(round((t - t0) / HOP))
            Lm = lvl(S, MID); Lt = lvl(S)
            ent, ext = {}, {}
            for j, q in enumerate(ph):                      # landmarks of every vowel
                if q[0] not in VOW: continue
                s_, e_ = idx(q[2]), idx(q[3])
                a = steepest(Lm, s_ - 24, s_ + 24, +1)
                if j + 1 < len(ph):
                    b = steepest(Lm, idx(ph[j + 1][2]) - 24, idx(ph[j + 1][2]) + 10, -1)
                else:
                    v = np.where(Lt[s_:] > Lt[s_:].max() - 20)[0]; b = s_ + int(v[-1]) if len(v) else None
                if a is None or b is None or b - a < 10: continue
                ent[j], ext[j] = a, b
            for j in ent:
                a, b = ent[j], ext[j]; q = ph[j]
                core = slice(a + 16, b - 16) if b - a > 40 else slice(a + (b - a) // 3, b - (b - a) // 3)
                ref = np.median(S[core], 0); prev = ph[j - 1][0] if j > 0 else '#'; nxt = ph[j + 1][0] if j + 1 < len(ph) else '#'
                ev = dict(g=g, singer=tk['singer'], take=tk['id'], vowel=q[0], prev=prev, next=nxt, conf=q[4],
                          dur=(b - a) * HOP, ref_level=float(lvl(ref[None])[0]), ref=(ref - lvl(ref[None])[0]).astype(np.float16))
                # entry: -150..+200 ms re the entry, each band re its held level
                if a - 30 >= 0 and a + 40 < len(S):
                    ev['entry'] = (S[a - 30:a + 40] - ref).astype(np.float16)
                    v = np.where(f0[max(a - 30, 0):a + 40] > 0)[0]; ev['von'] = float((v[0] - 30) * HOP) if len(v) else None
                if b - 40 >= 0 and b + 30 < len(S):
                    ev['exit'] = (S[b - 40:b + 30] - ref).astype(np.float16)
                # held vowel: 5 time bins
                if b - a >= 80:
                    bins = np.linspace(a + 16, b - 16, 6).astype(int)
                    ev['held'] = np.array([np.median(S[bins[i]:bins[i + 1]], 0) - ref for i in range(5)], np.float16)
                    ev['held_lv'] = [float(lvl(np.median(S[bins[i]:bins[i + 1]], 0)[None])[0] - lvl(ref[None])[0]) for i in range(5)]
                    hb = [(bins[i] // 2, bins[i + 1] // 2) for i in range(5)]
                    ev['harm'] = np.array([np.nanmedian(H[x:y, :20], 0) for x, y in hb], np.float16)
                    ev['noise'] = np.array([np.nanmedian(N[x:y], 0) for x, y in hb], np.float16)
                    ev['env'] = np.array([envelope(H[x:y], f0[2 * x:2 * y:2]) for x, y in hb], np.float16)
                    fv = f0[a:b]
                    if (fv > 0).mean() > 0.95:
                        fv = np.where(fv > 0, fv, np.nan); fv = np.interp(np.arange(len(fv)), np.where(~np.isnan(fv))[0], fv[~np.isnan(fv)])
                        ev['f0'] = float(np.median(fv)); ev['vib'] = vibrato(fv[16:-16] if len(fv) > 112 else fv)
                        ev.update(pitch_shape(fv))
                E.append(ev)
            # consonants between two vowels with landmarks: span exit -> entry, 10 time bins re the two vowels
            vj = sorted(ent)
            for u, w_ in zip(vj[:-1], vj[1:]):
                cs = [ph[i][0] for i in range(u + 1, w_)]
                if not cs or any(c in VOW for c in cs): continue
                a, b = ext[u], ent[w_]
                if b - a < 4: continue
                r = 0.5 * (np.median(S[ent[u] + (ext[u] - ent[u]) // 3:ext[u] - (ext[u] - ent[u]) // 3], 0) + np.median(S[ent[w_] + (ext[w_] - ent[w_]) // 3:ext[w_] - (ext[w_] - ent[w_]) // 3], 0))
                bins = np.linspace(a, b, 11).astype(int)
                sp = np.array([np.median(S[bins[i]:max(bins[i + 1], bins[i] + 1)], 0) - r for i in range(10)], np.float16)
                fa, fb = ph[u][0], ph[w_][0]
                c1 = cents(np.median(f0[ent[u]:ext[u]][f0[ent[u]:ext[u]] > 0])) if (f0[ent[u]:ext[u]] > 0).sum() > 5 else None
                c2 = cents(np.median(f0[ent[w_]:ext[w_]][f0[ent[w_]:ext[w_]] > 0])) if (f0[ent[w_]:ext[w_]] > 0).sum() > 5 else None
                tr = None
                if c1 is not None and c2 is not None and abs(c2 - c1) >= 100:      # where the pitch moves, re the consonant
                    seg = np.arange(ent[u], ext[w_]); cc = np.where(f0[seg] > 0, cents(np.maximum(f0[seg], 1)), np.nan)
                    half = (c1 + c2) / 2; s_ = np.sign(c2 - c1); x_ = np.where(s_ * (cc - half) > 0)[0]
                    if len(x_):
                        tm = seg[x_[0]]; tr = dict(step=float(c2 - c1), mid_re_exit=float((tm - a) * HOP), cons_dur=float((b - a) * HOP),
                                                   mid_re_entry=float((tm - b) * HOP))
                        lo_, hi_ = c1 + 0.1 * (c2 - c1), c1 + 0.9 * (c2 - c1)
                        x1 = np.where(s_ * (cc - lo_) > 0)[0]; x2 = np.where(s_ * (cc - hi_) > 0)[0]
                        if len(x1) and len(x2): tr['dur'] = float((x2[0] - x1[0]) * HOP)
                E.append(dict(g=g, singer=tk['singer'], take=tk['id'], cons=cs, cls=[CLS.get(c, '?') for c in cs], prev=fa, next=fb,
                              dur=(b - a) * HOP, span=sp, pitch=tr, voiced_frac=float((f0[a:b] > 0).mean())))
    return E


if __name__ == '__main__':
    E = events(); pickle.dump(E, open(D + 'events.pkl', 'wb'))
    nv = sum('vowel' in e for e in E); nc = sum('cons' in e for e in E)
    print('events', len(E), 'vowels', nv, 'consonant spans', nc, 'singers', len({e['singer'] for e in E}))
