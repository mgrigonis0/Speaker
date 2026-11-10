"""Step 2 diagnostics (physics of the hiss and the burst), read-only: what the BODY already computes during each consonant
of the row line, and how our stop releases compare with real ones. No model change; no noise source.

A. Network state per consonant event (singer.PROBE copies the section pressures P, boundary flows U and the slow mean
   branch flows at every 10 ms chunk). For each event (middle 50 % of its hold; +-1 chunk when the hold is zero):
   constriction = the narrowest tract section above the epilarynx; A_c its area; Q the mean flow through it (slow branch
   flow of its downstream boundary); intraoral pressure = pressure in the section behind it; dp_c = behind - in front;
   jet speed v = Q / A_c; Mach = v / c; Re = rho v d / mu with d = 2 sqrt(A_c / pi); Bernoulli check dp_c vs rho v^2 / 2;
   glottis: mean flow, mean area, transglottal drop P[sub] - P[sup], subglottal pressure.
   Chunk snapshots alias the 100-200 Hz voicing: pressures are means of snapshots over the window (random phase), flows use
   the slow branch flows. Limits: 10 ms resolution, one render.
B. Release transient (real vs ours, same measure): peak of the > 1 kHz high-passed signal within +-10 ms of the stop's
   release (label end / event end), dB re the rms of the following vowel's middle 50 % (Massey 1994's convention: peak
   transient vs vowel rms, measured on 10 speakers; ours is a variant: high-passed peak, +-10 ms window, hand-picked).
   Real: NUS-48E men, sung, onset (CV) stops, files that passed the M4 alignment gate.
Usage (from prototype/): python3 probe_consonants.py [--cached]   -> ../renders/probe_consonants.json
"""
import os, sys, json, pickle, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')
CACHE = os.path.join(os.environ.get('PROBE_CACHE', '/tmp'), 'probe_row_geo.pkl')
RHO, MU, CSND = 0.00114, 1.86e-4, 35000.0
CMH2O = 980.665
STOPS = {'P', 'T', 'K', 'B', 'D', 'G'}


def render():
    import singer as S, lyrics as LY, score as SC, judge
    art = SC.build(LY.parse(judge.ROW_TEXT, judge.ROW_NOTES), S.CPS)
    S.PROBE = []
    y, log = S.sing(None, P0=5.7, art=art)
    probe = S.PROBE; S.PROBE = None
    ev = [[k, ph, float(a), float(b), p] for k, ph, a, b, p in art['events']]
    pickle.dump(dict(probe=probe, y=y, events=ev, cps=S.CPS), open(CACHE, 'wb'))
    return probe, y, ev, S.CPS


def analyse(probe, ev, cps):
    p0 = probe[0]; tract = p0['tract']; nt = len(tract)
    bmap = {(int(l), int(r)): b for b, (l, r) in enumerate(zip(p0['bl'], p0['br']))}
    rad = {int(l): b for b, (l, bt) in enumerate(zip(p0['bl'], p0['bt'])) if bt == 1}      # lip radiation boundary
    ep = int(np.ceil(3.2 / float(p0['dx'][tract[0]])))
    rows = []
    for k, ph, a, b, p in ev:
        i0, i1 = int(a * cps), int(b * cps)
        mid = 0.5 * (i0 + i1)
        lo, hi = (int(np.ceil(i0 + 0.25 * (i1 - i0))), int(np.floor(i0 + 0.75 * (i1 - i0)))) if i1 - i0 >= 3 else (int(mid) - 1, int(mid) + 1)
        sel = [q for q in probe if lo <= q['i'] <= hi]
        if not sel:
            continue
        A = np.mean([q['A'][tract] for q in sel], 0)
        jm = ep + int(np.argmin(A[ep:]))
        Ac = float(A[jm])
        # the constriction is the whole contiguous narrow region around the minimum (a closure spans several sections; the
        # first version read neighbours that were themselves closed, giving 110 mL/s through a 0.01 cm^2 closure)
        lim = 1.5 * Ac + 0.01
        j0 = jm
        while j0 - 1 >= ep and A[j0 - 1] <= lim: j0 -= 1
        j = jm
        while j + 1 < nt and A[j + 1] <= lim: j += 1
        U = np.mean([abs(q['ulp'][bmap[(tract[j], tract[j + 1])]] if j + 1 < nt else q['ulp'][rad[tract[j]]]) for q in sel])
        Pb = np.mean([q['P'][tract[j0 - 1]] for q in sel])
        Pf = np.mean([q['P'][tract[j + 1]] for q in sel]) if j + 1 < nt else 0.0
        Pb_max = max(q['P'][tract[j0 - 1]] for q in sel)
        v = U / Ac
        d = 2 * np.sqrt(Ac / np.pi)
        gb = sel[0]['gb']
        dpg = np.mean([q['P'][int(q['bl'][gb])] - q['P'][int(q['br'][gb])] for q in sel])
        rows.append(dict(ph=p, kind=k, t_on=round(a, 3), t_off=round(b, 3), n=len(sel), sec=jm, sec_of=nt, width=j - j0 + 1,
                         A_c=round(Ac, 3), Q_mls=round(U, 1), P_intraoral=round(Pb / CMH2O, 2), P_peak=round(Pb_max / CMH2O, 2),
                         dp_c=round((Pb - Pf) / CMH2O, 2),
                         v_ms=round(v / 100, 1), mach=round(v / CSND, 3), Re=int(RHO * v * d / MU),
                         bernoulli=round(0.5 * RHO * v * v / CMH2O, 2),
                         Ug_mls=round(float(np.mean([q['ug'] for q in sel])), 1), Ag_cm2=round(float(np.mean([q['ag'] for q in sel])), 4),
                         dp_glottis=round(dpg / CMH2O, 2), Ps=round(float(np.mean([q['ps'] for q in sel])) / CMH2O, 2)))
    return rows


def hp(x, sr, fc=1000.0):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(4, fc, 'highpass', fs=sr, output='sos'), x)


def release_db(x, xh, sr, t_rel, v0, v1):
    a, b = int((t_rel - 0.010) * sr), int((t_rel + 0.010) * sr)
    va, vb = int((v0 + 0.25 * (v1 - v0)) * sr), int((v0 + 0.75 * (v1 - v0)) * sr)
    if a < 0 or vb - va < int(0.01 * sr) or b > len(x):
        return None
    return 20 * np.log10(np.max(np.abs(xh[a:b])) / (np.sqrt(np.mean(x[va:vb] ** 2)) + 1e-12) + 1e-12)


def ours_release(y, ev, cps):
    out = {}
    xh = hp(y, 44100)
    notes_t = None
    for n, (k, ph, a, b, p) in enumerate(ev):
        if p not in STOPS or (p == 'D' and n + 1 < len(ev) and ev[n + 1][4] == 'ZH'):
            continue                                   # affricates are D + ZH / T + SH in the score: left out
        nxt = [e for e in ev if e[2] > b + 0.02]
        v1 = min([e[2] for e in nxt] + [b + 0.3])
        r = release_db(y, xh, 44100, b, b, v1)
        if r is not None:
            out.setdefault(p.lower(), []).append(round(r, 1))
    return out


def real_release():
    import m4_consonant_reference as M4
    ref = json.load(open(os.path.join(REN, 'm4_consonant_reference.json')))
    bad = {k for k, v in ref['alignment'].items() if v.get('excluded')}
    res = {}
    for w in sorted(glob.glob(os.path.join(M4.WAV, '*_sing_*.wav'))):
        base = os.path.basename(w)[:-4]
        if base.split('_')[0] not in M4.MALE or base in bad:
            continue
        sr, x = M4.read_wav(w)
        k = M4.label_scale(sr)
        seq = [(a * k, b * k, ph) for a, b, ph in M4.load_labels(os.path.join(M4.NUS, base + '.txt'))]
        xh = hp(x, sr)
        for t in M4.tokens_of(seq):
            if t['ph'] in ('p', 't', 'k', 'b', 'd', 'g') and t['pos'] == 'CV' and t['vow'] is not None:
                r = release_db(x, xh, sr, t['t1'], t['vow'][0], t['vow'][1])
                if r is not None:
                    res.setdefault(t['ph'], []).append(r)
    return {ph: dict(n=len(v), med=round(float(np.median(v)), 1), p25=round(float(np.percentile(v, 25)), 1),
                     p75=round(float(np.percentile(v, 75)), 1)) for ph, v in res.items()}


def main():
    probe, y, ev, cps = (lambda d: (d['probe'], d['y'], d['events'], d['cps']))(pickle.load(open(CACHE, 'rb'))) \
        if '--cached' in sys.argv and os.path.exists(CACHE) else render()
    rows = analyse(probe, ev, cps)
    print('%-3s %-6s %6s %6s %3s %5s %6s %6s %6s %6s %6s %6s %6s %6s %6s %6s' % (
        'ph', 'kind', 't_on', 't_off', 'w', 'A_c', 'Q', 'Pintra', 'Ppeak', 'dp_c', 'v m/s', 'Mach', 'Re', 'Bern', 'dp_gl', 'Ug'))
    for r in rows:
        print('%-3s %-6s %6.3f %6.3f %3d %5.2f %6.1f %6.2f %6.2f %6.2f %6.1f %6.3f %6d %6.2f %6.2f %6.1f' % (
            r['ph'], r['kind'], r['t_on'], r['t_off'], r['width'], r['A_c'], r['Q_mls'], r['P_intraoral'], r['P_peak'],
            r['dp_c'], r['v_ms'], r['mach'], r['Re'], r['bernoulli'], r['dp_glottis'], r['Ug_mls']))
    ours = ours_release(y, ev, cps)
    print('\nrelease transient, dB re vowel rms (ours):', ours)
    real = real_release()
    print('release transient, NUS-48E men sung CV stops (median [IQR] n):')
    for ph, q in real.items():
        print('  %-2s %6.1f [%5.1f, %5.1f] n=%d' % (ph, q['med'], q['p25'], q['p75'], q['n']))
    json.dump(dict(events=rows, ours_release_db=ours, real_release_db=real,
                   note='probe: step 2 physics diagnostics; see research/notes/physics-hiss-burst-2026-11-03.md'),
              open(os.path.join(REN, 'probe_consonants.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
