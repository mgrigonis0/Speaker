"""S3g: soft-phonation range of the fold model (singer setting: slices tri=2, posture mode, /a/ STORY96).

Probes (replacing the temporary /tmp/addscan.py, /tmp/ramp.py, /tmp/rise3.py of S3f):
  steady(gap, P)   one static setting: glottal-area swing, radiated level, F0, contact fraction
  scan()           phonation threshold (pressure ramp up) and offset (ramp down) vs vocal-process half-gap
  level_range()    radiated level from threshold to 7 cmH2O at the modal gap
  rise()           phrase-onset rise time (-30 -> -6 dB) of singer.sing, VocalSet 51/119/260/524 ms (p10..p75)
gap = vocal-process half-gap x02 (cm) of the upper mass; the lower mass keeps the posture rule's convergence
x01 = x02 + T (0.05 - 0.15 TA).
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_glottis as G
import singer as S

FS = G.FS_INT; CD = 16


def _prm(n, ct, gap, ata=S.ATA):
    nc = n // CD + 1
    prm, ach = S.rules(np.full(nc, ct), np.full(nc, ata), np.full(nc, S.ALC))
    conv = prm[:, 13] - prm[:, 14]
    prm[:, 14] = gap; prm[:, 13] = gap + conv
    return prm, float(np.median(ach))


def sim(Pl, ct=0.3, gap=None, ach=None, tri=2.0, colk=1.0, mod=None, arr=None):
    n = len(Pl)
    prm, a0 = _prm(n, ct, 0.0 if gap is None else gap)
    if gap is None:                                   # posture's own adduction
        prm, a0 = S.rules(np.full(n // CD + 1, ct), np.full(n // CD + 1, S.ATA), np.full(n // CD + 1, S.ALC))
        a0 = float(np.median(a0))
    if mod is not None:
        mod(prm)
    a, kk = (S.arr, S.keys) if arr is None else arr
    return G.simulate_bcm(a['A'], a['dx'], a['wall'], a['S'], a['wm'], a['wr'], a['wk'], a['bl'], a['br'], a['bt'],
                          a['bA'], a['blen'], n, kk['glottis_b'], np.asarray(Pl, float) * G.CMH2O, prm, CD,
                          np.full(n, a0 if ach is None else ach), colk, 1.0, tri)


def frames(out, Ag, win=0.02):
    """per-frame radiated level (dB) and glottal-area swing (p95-p5, cm^2)"""
    h = int(win * FS); k = len(out) // h
    o = out[:k * h].reshape(k, h); g = Ag[:k * h].reshape(k, h)
    lev = 20 * np.log10(np.sqrt(np.mean(o ** 2, 1)) + 1e-12)
    sw = np.percentile(g, 95, 1) - np.percentile(g, 5, 1)
    return lev, sw


def steady(gap, P, ct=0.3, dur=0.4, **kw):
    n = int(dur * FS)
    Pl = P * np.minimum(1, np.arange(n) / 5000)
    out, Ug, Ag, Ps, c1, c2 = sim(Pl, ct, gap, **kw)
    h = n // 2
    g = Ag[h:]
    return dict(swing=float(np.percentile(g, 95) - np.percentile(g, 5)), amin=float(g.min()),
                level=float(20 * np.log10(np.sqrt(np.mean(out[h:] ** 2)) + 1e-12)),
                f0=float(S.f0_of(g)), cq=float(np.mean(c2[h:] > 0.0)), ug=float(Ug[h:].mean()))


def ramp(gap, Pmax=10.0, ct=0.3, T=1.6, **kw):
    """pressure 0 -> Pmax -> 0 (linear, T s each way); onset/offset pressure where the area swing crosses
    20 % of its maximum, and the level at each pressure on the way up"""
    n = int(T * FS)
    Pl = np.r_[np.linspace(0, Pmax, n), np.linspace(Pmax, 0, n)]
    out, Ug, Ag, Ps, c1, c2 = sim(Pl, ct, gap, **kw)
    lev, sw = frames(out, Ag)
    pf = Pl[::int(0.02 * FS)][:len(sw)]
    m = len(sw) // 2
    thr = 0.2 * sw.max() if sw.max() > 1e-4 else np.inf
    up = np.nonzero(sw[:m] > thr)[0]; dn = np.nonzero(sw[m:] > thr)[0]
    return dict(on=float(pf[up[0]]) if len(up) else np.nan, off=float(pf[m + dn[-1]]) if len(dn) else np.nan,
                P=pf[:m], lev=lev[:m], sw=sw[:m], swmax=float(sw.max()))


def scan(gaps=(0.0, 0.025, 0.05, 0.075, 0.1, 0.15, 0.2), ct=0.3, **kw):
    rows = []
    for g in gaps:
        r = ramp(g, ct=ct, **kw)
        rows.append((g * 10, r['on'], r['off'], r['swmax']))
        print(f'  half-gap {g*10:4.2f} mm  onset {r["on"]:5.2f}  offset {r["off"]:5.2f} cmH2O  max swing {r["swmax"]:.4f} cm2', flush=True)
    return rows


def level_range(gap=None, ct=0.3, Ps=(2, 2.5, 3, 3.5, 4, 5, 7), **kw):
    rows = []
    for P in Ps:
        r = steady(gap, P, ct, **kw)
        rows.append((P, r['level'], r['swing'], r['f0'], r['cq']))
        print(f'  P {P:4.1f}  level {r["level"]:6.1f} dB  swing {r["swing"]:.4f}  F0 {r["f0"]:6.1f}  CQ {r["cq"]:.2f}', flush=True)
    return rows


def rise_time(y, fs=44100):
    """phrase onset: time from -30 dB to -6 dB re the first note's settled level (10 ms frames)"""
    h = int(0.01 * fs); k = len(y) // h
    e = 10 * np.log10(np.mean(y[:k * h].reshape(k, h) ** 2, 1) + 1e-20)
    ref = np.median(e[int(0.4 / 0.01):int(0.8 / 0.01)])
    a = np.argmax(e > ref - 30); b = np.argmax(e > ref - 6)
    return (b - a) * 0.01


if __name__ == '__main__':
    import time
    t0 = time.time(); print(steady(None, 7.0)); print('t', time.time() - t0)


def growth(gap, P, ct=0.3, dur=0.25, **kw):
    """linear stability at fixed pressure: log-slope (1/s) of the glottal-area swing envelope (5 ms frames)
    while the swing is still small (< 2 % of the full-voice 0.3 cm^2); >0 = small motion grows"""
    n = int(dur * FS)
    Pl = P * np.minimum(1, np.arange(n) / 2000)
    out, Ug, Ag, Ps, c1, c2 = sim(Pl, ct, gap, **kw)
    h = int(0.005 * FS); k = n // h
    sw = np.ptp(Ag[:k * h].reshape(k, h), 1)
    t = (np.arange(k) + 0.5) * 0.005
    ok = (t > 0.03) & (sw < 0.006) & (sw > 1e-7)
    if ok.sum() < 4:
        return np.nan if sw[-1] < 1e-6 else (np.inf if sw[-1] > 0.006 else np.nan)
    return float(np.polyfit(t[ok], np.log(sw[ok]), 1)[0])


def linear_threshold(gap, Ps=np.arange(1.0, 16.1, 1.0), **kw):
    g = [growth(gap, P, **kw) for P in Ps]
    return Ps, np.array(g)


def snap(y, fs=44100):
    """closure snap: >6 kHz level in 2 ms frames, p99 / median and max / median (amplitude ratios) over the
    voiced frames (VocalSet male scales / messa / forte: p99 2.3-5.2, max <= 6)"""
    from scipy.signal import butter, sosfilt
    hp = sosfilt(butter(6, 6000, 'highpass', fs=fs, output='sos'), y)
    h = int(0.002 * fs); k = len(y) // h
    e = np.sqrt(np.mean(hp[:k * h].reshape(k, h) ** 2, 1))
    full = np.sqrt(np.mean(y[:k * h].reshape(k, h) ** 2, 1))
    v = full > 0.1 * np.median(full[full > 0.03 * full.max()])
    m = np.median(e[v])
    return float(np.percentile(e[v], 99) / m), float(e[v].max() / m)


def note_pitch(y, notes, fs=44100):
    """cents error per note (median Praat F0 over the middle 60 % of each note)"""
    import parselmouth
    p = parselmouth.Sound(y, fs).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=500)
    f = p.selected_array['frequency']; t = p.xs()
    out = []; t0 = 0.0
    for nt in notes:
        m, d = nt[0], nt[1]
        sel = (t > t0 + 0.2 * d) & (t < t0 + 0.8 * d) & (f > 0)
        out.append(float(1200 * np.log2(np.median(f[sel]) / S.midi_hz(m))) if sel.any() else np.nan)
        t0 += d
    return out


def report(y, notes, name=''):
    c = note_pitch(y, notes); s = snap(y); r = rise_time(y)
    print(f'{name}: cents {[round(v, 1) for v in c]}  snap p99 {s[0]:.2f} max {s[1]:.2f}  onset rise {r*1000:.0f} ms', flush=True)
    return dict(cents=c, snap=s[0], snap_max=s[1], rise_ms=r * 1000)
