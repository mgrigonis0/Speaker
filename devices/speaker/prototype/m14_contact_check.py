"""M14 - contact element check (2026-11-04). The pass criteria of HANDOFF "Next step 1", measured before listening:
  1. flow through a held closure ~0           (M13: 40-120 cm^3/s)        -> probe_consonants.analyse, Q_mls per stop
  2. pressure behind voiced stops near lung   (M13: 2-3 cmH2O, lung 5.7)  -> P_intraoral / P_peak per stop
  3. release shape inside the singers' range  (M12: share of the > 2 kHz energy of the 12 ms after the release that falls in
     its first 4 ms; real 0.19-0.44 by stop, ours 0.61-0.73)
  4. click count (click_count.py) vs kin2.
Release shape, one code for real and ours: release time = m5_release_reference.release (largest HF envelope rise); window
[t_rel - 1 ms, t_rel + 11 ms] of the 2 kHz high-passed signal (4th-order Butterworth); share = energy of its first 4 ms / all.
(The M12 numbers were computed in a scratch script with the same idea; the real side is recomputed here so ours and real
use the same code.) Real: NUS-48E men, sung, CV stops p t k b d g, files that passed the M4 alignment gate.
Hand-picked display / measure conventions (not model numbers): 2 kHz, 12 ms, 4 ms, -1 ms.
Usage (from prototype/): python3 m14_contact_check.py TAG [--real]   ->  ../renders/m14_TAG.json
  renders judge_harness_TAG.wav + harness_TAG.json (same as spectro_compare --tag TAG; run spectro_compare --no-render after)
"""
import os, sys, json, glob
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')
import m4_consonant_reference as M4
import m5_release_reference as M5

STOPS = ('p', 't', 'k', 'b', 'd', 'g')
CMH2O = 980.665


def shape(x, sr, t_rel):
    xh = sosfilt(butter(4, 2000.0, 'highpass', fs=sr, output='sos'), x)
    a = int(round((t_rel - 0.001) * sr)); b4 = a + int(round(0.004 * sr)); b = a + int(round(0.012 * sr))
    if a < 0 or b > len(xh):
        return None
    e = xh[a:b] ** 2
    return float(np.sum(e[:b4 - a]) / (np.sum(e) + 1e-30))


def real():
    fn = os.path.join(REN, 'm14_release_shape_real.json')
    if os.path.exists(fn):
        return json.load(open(fn))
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
        E = M5.env_db(x, sr); L = M5.lf_db(x, sr)
        for t in M4.tokens_of(seq):
            if t['ph'] in STOPS and t['pos'] == 'CV' and t['vow'] is not None:
                r = M5.release(x, sr, t['t0'], t['t1'], t['vow'][0], t['vow'][1], E, L)
                if r is not None and r.get('found'):
                    s = shape(x, sr, r['t_rel'])
                    if s is not None:
                        res.setdefault(t['ph'], []).append(s)
    out = {ph: dict(n=len(v), q=[round(float(np.percentile(v, q)), 3) for q in (25, 50, 75)]) for ph, v in res.items()}
    json.dump(out, open(fn, 'w'), indent=1)
    return out


def contact_flow(probe, aopen, events, cps):
    """exact closure check from the chunk-end snapshots: during the middle 50 % of each stop's hold, the boundaries next to a
    cell in contact (score aopen == 0): mean |U| there (cm^3/s, instantaneous snapshot, not the 5 Hz mean flow that lags
    ~30 ms), and the pressure in the first open cell behind (glottis side of) the contact."""
    p0 = probe[0]; tract = p0['tract']; nt = len(tract)
    bmap = {(int(l), int(r)): b for b, (l, r) in enumerate(zip(p0['bl'], p0['br']))}
    rad = {int(l): b for b, (l, bt) in enumerate(zip(p0['bl'], p0['bt'])) if bt == 1}
    out = []
    for k, ph, a, b, p in events:
        if k != 'stop':
            continue
        i0, i1 = int(a * cps), int(b * cps)
        lo, hi = (int(np.ceil(i0 + 0.25 * (i1 - i0))), int(np.floor(i0 + 0.75 * (i1 - i0)))) if i1 - i0 >= 3 else (i0, max(i0, i1))
        us, pb = [], []
        for q in probe:
            i = q['i']
            if i < lo or i > hi or i >= len(aopen):
                continue
            # a cell is in contact at the chunk end only if it is shut at both edges of the next chunk too
            sh = np.nonzero((aopen[i] <= 0) & (aopen[min(i + 1, len(aopen) - 1)] <= 0))[0]
            if not len(sh):
                continue
            j0 = int(sh[0])
            bs = set()
            for j in sh:
                if j > 0: bs.add(bmap[(tract[j - 1], tract[j])])
                bs.add(bmap[(tract[j], tract[j + 1])] if j + 1 < nt else rad[tract[j]])
            us.append(max(abs(q['U'][bb]) for bb in bs))
            pb.append(q['P'][tract[j0 - 1]] / CMH2O if j0 > 0 else np.nan)
        out.append(dict(ph=p, t_on=round(a, 3), n=len(us), U_contact_max=round(float(np.max(us)), 4) if us else None,
                        P_behind=round(float(np.nanmean(pb)), 2) if pb else None, P_behind_max=round(float(np.nanmax(pb)), 2) if pb else None))
    return out


def releases(x, sr, stops, E=None, L=None):
    """stops: [(phone, t_on, t_off)] in time order. The M5 search window [t0 - 70 ms, t_end + 10 ms] is started no earlier
    than 15 ms after the previous stop's found release (Routine 1 fix 2026-11-04: the d of "gently" was given the t release of
    "boat")."""
    E = E if E is not None else M5.env_db(x, sr); L = L if L is not None else M5.lf_db(x, sr)
    Tend = len(x) / sr; prev = -1.0; rel = []
    for p, a, b in sorted(stops, key=lambda z: z[1]):
        if b > Tend - 0.4:
            continue
        t0 = max(a, prev + 0.015 + 0.070)
        r = M5.release(x, sr, t0, max(b, t0), b + 0.03, min(b + 0.15, Tend - 0.01), E, L)
        if r is None or not r.get('found'):
            rel.append(dict(ph=p, t_off=round(b, 3), found=False)); continue
        prev = r['t_rel']
        rel.append(dict(ph=p, t_off=round(b, 3), found=True, t_rel=round(r['t_rel'], 4), share4=round(shape(x, sr, r['t_rel']), 3),
                        level_db=round(r['level_db'], 1), voiced=r['voiced']))
    return rel


def ours(tag):
    import singer as S, probe_consonants as PC, judge, score as SC, pickle
    S.PROBE = []
    wav, cents, art = judge.render('harness_' + tag, SC.build)
    probe = S.PROBE; S.PROBE = None
    meta = dict(notes=[list(n) for n in art['notes']], events=[[k, ph, float(a), float(b), p] for k, ph, a, b, p in art['events']],
                cents=cents, wav=os.path.basename(wav))
    json.dump(meta, open(os.path.join(REN, 'harness_%s.json' % tag), 'w'), indent=1)
    pickle.dump(dict(probe=probe, aopen=art['aopen'], areas=art['areas'], events=meta['events'], cps=S.CPS),
                open(os.path.join(os.environ.get('PROBE_CACHE', '/tmp'), 'm14_%s.pkl' % tag), 'wb'))
    rows = PC.analyse(probe, meta['events'], S.CPS)
    cf = contact_flow(probe, art['aopen'], meta['events'], S.CPS)
    sr, x = M4.read_wav(wav)
    E = M5.env_db(x, sr); L = M5.lf_db(x, sr)
    stops_ = [(p, a, b) for k, ph, a, b, p in meta['events'] if k == 'stop']
    rel = releases(x, sr, stops_, E, L)
    stops = [dict(ph=r['ph'], t_on=r['t_on'], Q_mls=r['Q_mls'], P_intraoral=r['P_intraoral'], P_peak=r['P_peak'], A_c=r['A_c'])
             for r in rows if r['kind'] == 'stop']
    return dict(stops=stops, contact=cf, releases=rel, wav=os.path.basename(wav))


if __name__ == '__main__':
    if sys.argv[1] == '--wav':
        # any wav with a stop list json {"stops": [[phone, t_on, t_off], ...]} (VocalTractLab yardstick)
        sr, x = M4.read_wav(sys.argv[2]); st = json.load(open(sys.argv[3]))['stops']
        for r in releases(x, sr, [tuple(z) for z in st]):
            print('  ', r)
        sys.exit(0)
    tag = sys.argv[1]
    R = real() if '--real' in sys.argv else None
    o = ours(tag)
    o['real_share4'] = R
    json.dump(o, open(os.path.join(REN, 'm14_%s.json' % tag), 'w'), indent=1)
    print('held closures (middle of hold):')
    for s in o['stops']:
        print('  %-2s t %.2f  Q %6.1f cm3/s  P_behind %5.2f (peak %5.2f) cmH2O  A_c %.3f' % (s['ph'], s['t_on'], s['Q_mls'], s['P_intraoral'], s['P_peak'], s['A_c']))
    print('contact boundaries (instantaneous):')
    for c in o['contact']:
        print('  ', c)
    print('releases (share of > 2 kHz energy in the first 4 ms of 12 ms):')
    for r in o['releases']:
        print('  ', r)
    if R:
        print('real (NUS men sung CV) share4 q25/50/75:', {k: v['q'] for k, v in R.items()})
