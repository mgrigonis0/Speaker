"""M20 - bench test of the vocal tract at a stop release (2026-11-05). Measurement only: no model change.

Why: with the seal on (M14 contact element) the singer's releases came out +11..+44 dB re the vowel (singers' /t/ -8.9
[-13.3..-5.9], Massey 1994: stop transients 15-20 dB below the vowel). Before building anything on the seal: is the excess
in the tract physics itself, in how the singer's body moves into / out of a closure, or in the 1D ringing?

Bench: the SAME solver the singer uses (phys_glottis.simulate_bcm_chunk, 10 ms chunks, the singer's fold rules and posture
via singer.rules), on a plain straight tract (17 cm, 3 cm^2 everywhere: a neutral vowel), nose and piriform off, a closure
of two cells about 2 cm behind the lips (an alveolar /t/). One "a-t-a": lungs ramp to 5.7 cmH2O over singer.ONSET, folds
adduct and phonate (CT 0.3); the closure closes over 30 ms; the folds abduct to the singer's /h/ adduction (H_ADD) during
the hold, widest 10 ms before release and re-adducting over GL_READD after it (score.py's voiceless-stop timing); the
closure releases at REL_RATE; vowel after.

Variants (env-free, one process): contact element on / off; release rate 25 / 100 / 400 cm^2/s; moving-wall volume on
(the closed cells' area itself ramps, as in the singer) / off (cells keep the open area, only the contact gap opens);
grid 42 / 80 cells.
Measures (same code as the singers'): M5 release level re the following vowel (`m5_release_reference.release`);
M15 10-20 kHz re 2-10 kHz after the release; peak radiated dU/dt in the first 3 ms vs the quasi-steady estimate
rate x sqrt(2 P / rho) (Massey eq. 2.10-2.11: U ~ A_c(t) sqrt(2P/rho) while the kinetic loss dominates); pressure
behind the closure just before the release.
Usage (prototype/): python3 m20_tube_release.py -> ../renders/m20_tube_release.json, wavs in ../renders/m20_*.wav
"""
import os, sys, json, wave, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_glottis as G
import singer as S
import score as SC
import m5_release_reference as M5
import m15_release_hf as M15

REN = os.path.join(HERE, '..', 'renders')
FS = G.FS_INT; CH = S.CH; CD = S.CD
L_TR, A_TR = 17.0, 3.0
T_CLOSE, HOLD, T_END = 0.90, 0.117, 1.50          # closure reached at T_CLOSE; hold = NUS men's voiceless stop median
CLOSING = 0.03
A_CL = 0.01                                        # = singer.A_CLOSED (the network floor at a closure)


def run(contact=True, rate=100.0, moving=True, ncell=42, behind=2.0, P0=5.7, herm=False, cvol=0.0, dbg=None, ncl=2, peel=None, true=False, sub=10):
    # cvol: a tried-and-reverted solver option (M20 note); kept as an argument so the record of the call stays readable
    A0 = np.full(ncell, A_TR)
    import phys_tract as PT
    _rs = PT.resample_area
    PT.resample_area = lambda a, L, dx_target=L_TR / ncell: _rs(a, L, dx_target)     # bench only: the grid under test
    try:
        arr, keys = G.build(A0, L_TR, nose=False, piriform=False)
    finally:
        PT.resample_area = _rs
    NS, NB = len(arr['A']), len(arr['bl']); tr = keys['tract']; dxc = L_TR / ncell
    jc = [ncell - 1 - int(round(behind / dxc)) + k for k in range(ncl)]      # the closure cells (glottis -> lips order)
    sec = [tr[j] for j in jc]
    peel = np.zeros(ncl) if peel is None else np.asarray(peel, float)        # per-cell release delay (s)
    t_rel = T_CLOSE + HOLD; N = int(T_END * FS); nch = N // CH
    t = np.arange(N) / FS
    ro = int(S.ONSET * FS); Pl = np.full(N, P0); Pl[:ro] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(ro) / ro); Pl *= G.CMH2O
    # adduction: phrase onset ramp, then the voiceless-stop gesture (score.py: open from closure, widest GL_PEAK before
    # release, re-adduct over GL_READD)
    add = np.ones(N); ra = int(S.ADD_ONSET * FS); add[:ra] = 0.5 - 0.5 * np.cos(np.pi * np.arange(ra) / ra)
    tp = t_rel - SC.GL_PEAK; mj = lambda u: (lambda v: 10 * v ** 3 - 15 * v ** 4 + 6 * v ** 5)(np.clip(u, 0, 1))
    g = np.minimum(mj((t - T_CLOSE) / (tp - T_CLOSE)), 1 - mj((t - tp) / SC.GL_READD))
    add = np.minimum(add, 1 - (1 - SC.H_ADD) * g)
    # closure cells' open area per chunk edge (the area the network sees) and the true opening (contact gap)
    tc = np.arange(nch + 1) * CH / FS
    def cell_area(tt):
        if tt < T_CLOSE - CLOSING:
            return A_TR
        if tt < T_CLOSE:
            u = (tt - (T_CLOSE - CLOSING)) / CLOSING; return A_CL + (A_TR - A_CL) * (1 - mj(u))
        if tt < t_rel:
            return A_CL
        return min(A_TR, A_CL + rate * (tt - t_rel))
    def cell_area(tt, d):
        if tt < T_CLOSE - CLOSING:
            return A_TR
        if tt < T_CLOSE:
            u = (tt - (T_CLOSE - CLOSING)) / CLOSING; return A_CL + (A_TR - A_CL) * (1 - mj(u))
        if tt < t_rel + d:
            return A_CL
        return min(A_TR, A_CL + rate * (tt - t_rel - d))
    a_edge = np.array([[cell_area(x, d) for d in peel] for x in tc])                      # (nch+1, ncl)
    gap_edge = np.array([[a if x < T_CLOSE else (0.0 if x < t_rel + d else min(A_TR, rate * (x - t_rel - d)))
                          for a, d in zip(row, peel)] for x, row in zip(tc, a_edge)])
    # singer.py's area path: chunk-edge slopes by central difference, monotone-limited (Fritsch-Carlson: 0 at an extremum,
    # <= 3 x the smaller neighbouring slope), Hermite inside the chunk (herm=True); herm=False = linear inside the chunk
    dch = np.diff(a_edge, axis=0) / (CH / FS); v_edge = np.zeros_like(a_edge)
    d0, d1 = dch[:-1], dch[1:]; mc = 0.5 * (d0 + d1); lim = 3.0 * np.minimum(np.abs(d0), np.abs(d1))
    v_edge[1:-1] = np.where(d0 * d1 > 0, np.sign(mc) * np.minimum(np.abs(mc), lim), 0.0)
    if true:
        # C3 bench (R5): the closure cells' TRUE area at 1 ms frames (sub per chunk), floor 1e-4 at contact, monotone slopes
        A_T = 1e-4
        def true_area(tt, d):
            if tt < T_CLOSE - CLOSING:
                return A_TR
            if tt < T_CLOSE:
                u = (tt - (T_CLOSE - CLOSING)) / CLOSING; return A_T + (A_TR - A_T) * (1 - mj(u))
            if tt < t_rel + d:
                return A_T
            return min(A_TR, A_T + rate * (tt - t_rel - d))
        ts_ = np.arange(nch * sub + 1) * (CH / FS) / sub
        a_sub = np.array([[true_area(x, d) for d in peel] for x in ts_])
        dd = np.diff(a_sub, axis=0) / ((CH / FS) / sub); m_sub = np.zeros_like(a_sub)
        d0_, d1_ = dd[:-1], dd[1:]; mc_ = 0.5 * (d0_ + d1_); lim_ = 3.0 * np.minimum(np.abs(d0_), np.abs(d1_))
        m_sub[1:-1] = np.where(d0_ * d1_ > 0, np.sign(mc_) * np.minimum(np.abs(mc_), lim_), 0.0)
    st = [np.zeros(NS), np.zeros(NB), np.zeros(NS), np.zeros(NS), np.zeros(NB), np.zeros(2 * G.NSLICE * (G.NV + 1)), np.zeros(2)]
    ulp = np.zeros(NB); hfs = np.zeros(4 * NB + 4 * NS); CTST = np.zeros(NB)
    out = np.zeros(N); pbehind = np.zeros(nch); ugc = np.zeros(nch)
    nf = G.aspiration_source(N, 14)
    for i in range(nch):
        s0 = i * CH; r0 = s0 // CD; r1 = r0 + CH // CD + 1
        rows = np.minimum(np.arange(r0, r1) * CD, N - 1)
        ta = S.ta_of(Pl[rows] / G.CMH2O)
        prm, ach = S.rules(np.full(len(rows), 0.3), ta, np.full(len(rows), S.ALC), add[rows], ta_post=ta)
        kw = {}
        a0, a1 = a_edge[i], a_edge[i + 1]
        if moving:
            arr['A'][sec] = a0
            if np.any(a1 != a0):
                Ae = arr['A'].copy(); Ae[sec] = a1
                kw = dict(A_end=Ae)                                           # linear area path inside the chunk
                if herm:
                    dxs = float(arr['dx'][sec[0]]); dV0 = np.zeros(NS); dV1 = np.zeros(NS)
                    dV0[sec] = v_edge[i] * dxs; dV1[sec] = v_edge[i + 1] * dxs; kw.update(dV0=dV0, dV1=dV1)
        else:
            arr['A'][sec] = A_TR
        if true:
            As_ = np.tile(arr['A'], (sub + 1, 1)); Ms_ = np.zeros_like(As_)
            As_[:, sec] = a_sub[i * sub:(i + 1) * sub + 1]; Ms_[:, sec] = m_sub[i * sub:(i + 1) * sub + 1]
            arr['A'][sec] = a_sub[i * sub]
            kw = dict(A_sub=As_, M_sub=Ms_, tshut=1.1e-4)
        elif contact:
            g0, g1 = gap_edge[i], gap_edge[i + 1]
            if min(g0.min(), g1.min()) < A_CL or (tc[i] < t_rel + peel.max() + A_TR / rate and tc[i + 1] > T_CLOSE):
                gap0 = np.full(NS, 1e9); gap1 = np.full(NS, 1e9); gap0[sec] = g0; gap1[sec] = g1
                kw.update(gap0=gap0, gap1=gap1, ctst=CTST)
                if tc[i + 1] > t_rel and rate * (tc[i] - t_rel - peel.max()) < A_TR:   # releasing: per sample, own time and rate
                    rt0 = np.zeros(NS); rr = np.zeros(NS); rc = np.zeros(NS)
                    rt0[sec] = t_rel + peel - tc[i]; rr[sec] = rate; rc[sec] = A_TR
                    kw.update(rt0=rt0, rrate=rr, rcap=rc)
            else:
                CTST[:] = 0.0
        elif not moving and not true:
            raise ValueError('no closure at all')
        if dbg is not None and abs(tc[i] - t_rel) < 0.03:
            kw['dbg'] = np.zeros((CH, 12))
        o = G.simulate_bcm_chunk(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'],
                                 arr['br'], arr['bt'], arr['bA'], arr['blen'], CH, keys['glottis_b'], Pl[s0:s0 + CH].copy(),
                                 prm, CD, np.interp(np.arange(CH) / CD, np.arange(len(ach)), ach), S.COLK, 1.0, S.TRI, *st,
                                 nf[s0:s0 + CH].copy(), Ulp=ulp, hfst=hfs, **kw)
        if 'dbg' in kw:
            dbg.append((s0, kw['dbg']))
        out[s0:s0 + CH] = o[0]; pbehind[i] = st[0][tr[jc[0] - 1]]; ugc[i] = float(np.mean(o[1]))
        if true:
            arr['A'][sec] = a_sub[(i + 1) * sub]
        elif moving and np.any(a1 != a0):
            arr['A'][sec] = a1
    return out, pbehind / G.CMH2O, ugc, t_rel


def measure(out, pb, t_rel, rate, P0):
    y = G.to44(out); sr = 44100
    E = M5.env_db(y, sr); L = M5.lf_db(y, sr)
    r = M5.release(y, sr, T_CLOSE, t_rel, t_rel + 0.08, T_END - 0.05, E, L) or {}
    hf = M15.hf_ratio(y, sr, r['t_rel']) if r.get('found') else None
    i0 = int(t_rel * FS); w = out[i0:i0 + int(0.003 * FS)]
    ic = int(t_rel * FS / CH) - 1
    p_beh = float(pb[ic])
    est = rate * np.sqrt(2 * p_beh * G.CMH2O / G.RHO)               # cm^3/s^2, quasi-steady onset of dU/dt
    vow = out[int((t_rel + 0.12) * FS):int((T_END - 0.05) * FS)]
    pre = out[int(0.6 * FS):int((T_CLOSE - CLOSING - 0.02) * FS)]
    return dict(release=r, hf_10_20_re_2_10_db=hf, p_behind_cmh2o=round(p_beh, 2),
                dUdt_peak_3ms=float(np.max(np.abs(w))), dUdt_quasi_steady=float(est),
                peak_over_estimate_db=round(20 * np.log10(np.max(np.abs(w)) / est), 1),
                vowel_dUdt_rms=float(np.sqrt(np.mean(vow ** 2))), vowel_before_re_after_db=round(20 * np.log10(np.sqrt(np.mean(pre ** 2)) / np.sqrt(np.mean(vow ** 2))), 1), vowel_dUdt_p99=float(np.percentile(np.abs(vow), 99)))


def save(y, name):
    y = y / (np.max(np.abs(y)) + 1e-12) * 0.8
    with wave.open(os.path.join(REN, name), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((y * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    variants = [dict(contact=True, rate=100.0, moving=True, ncell=42), dict(contact=False, rate=100.0, moving=True, ncell=42),
                dict(contact=True, rate=100.0, moving=False, ncell=42), dict(contact=True, rate=25.0, moving=True, ncell=42),
                dict(contact=True, rate=400.0, moving=True, ncell=42), dict(contact=True, rate=100.0, moving=True, ncell=80)]
    if len(sys.argv) > 1:
        variants = variants[:int(sys.argv[1])]
    res = []
    for v in variants:
        out, pb, ugc, t_rel = run(**v)
        m = measure(out, pb, t_rel, v['rate'], 5.7)
        tag = 'm20_%s_r%d_%s_n%d.wav' % ('seal' if v['contact'] else 'leak', v['rate'], 'mov' if v['moving'] else 'fix', v['ncell'])
        save(G.to44(out), tag)
        res.append(dict(v, **m, wav=tag)); r = m['release']
        print(tag, 'level re vowel', r.get('level_db'), 'hf', m['hf_10_20_re_2_10_db'], 'P_behind', m['p_behind_cmh2o'],
              'peak/estimate dB', m['peak_over_estimate_db'], flush=True)
        json.dump(res, open(os.path.join(REN, 'm20_tube_release.json'), 'w'), indent=1)
