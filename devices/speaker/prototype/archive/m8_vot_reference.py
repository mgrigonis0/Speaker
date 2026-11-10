"""M8 - voice onset time (VOT) and the closure voicing fade of real singers' voiceless stops, from the audio (no model change).

Real: NUS-48E men, sung, voiceless CV and VCV stops p t k whose release M5 finds in the audio (m5_release_reference.release).
VOT = release -> first 1 ms frame from which the 80-500 Hz level stays within 10 dB of the following vowel's own level
for 10 ms (voicing running). Voiced-at-release tokens (voice through the burst) get VOT <= 0 by this rule.
Closure fade = how long before the release the 80-500 Hz level first falls 20 dB under the PRECEDING vowel's level
(only tokens with a vowel right before the stop, VCV): the time the voice keeps sounding into the closure is
(release - closure-fade time) subtracted from the label closure length is not used (labels unreliable).
Hand-picked measurement conventions (measurement only, not model numbers): 10 dB / 10 ms voicing rule, 20 dB fade rule,
80-500 Hz band (as M5).
Usage (from prototype/): python3 m8_vot_reference.py -> ../renders/m8_vot_reference.json
"""
import os, sys, json, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')
import m4_consonant_reference as M4
import m5_release_reference as M5


def vot_of(L, te, t_rel, lv):
    i0 = int(np.searchsorted(te, t_rel))
    for j in range(max(i0 - 30, 0), min(i0 + 200, len(L) - 10)):
        if np.all(L[j:j + 10] > lv - 10):
            return 1000.0 * float(te[j] - t_rel)
    return float('nan')


def fade_of(L, te, t_rel, lprev):
    """ms before the release at which the voice level first drops 20 dB under the preceding vowel's level (searching back
    from the release: the last frame still within 20 dB)."""
    i0 = int(np.searchsorted(te, t_rel))
    for j in range(i0, max(i0 - 250, 0), -1):
        if L[j] > lprev - 20:
            return 1000.0 * float(t_rel - te[j])
    return float('nan')


def main():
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
        te = E[1]; n = min(len(te), len(L)); te, Ln = te[:n], L[:n]
        for i, t in enumerate(M4.tokens_of(seq)):
            if t['ph'] not in ('p', 't', 'k') or t['pos'] not in ('CV', 'VCV') or t['vow'] is None:
                continue
            r = M5.release(x, sr, t['t0'], t['t1'], t['vow'][0], t['vow'][1], E, L)
            if not r or not r.get('found'):
                continue
            v0, v1, _ = t['vow']; ivb = int(np.searchsorted(te, 0.5 * (v0 + v1)))
            lv = float(np.median(Ln[max(ivb - 20, 0):ivb + 20]))
            rec = dict(vot=vot_of(Ln, te, r['t_rel'], lv), fade=float('nan'))
            # preceding vowel: the label just before the stop label, if it is a vowel
            prev = [s for s in seq if s[1] <= t['t0'] + 1e-6]
            if prev and prev[-1][2] in M4.VOW and prev[-1][1] - prev[-1][0] > 0.04:
                p0, p1 = prev[-1][0], prev[-1][1]; ip = int(np.searchsorted(te, 0.5 * (p0 + p1)))
                rec['fade'] = fade_of(Ln, te, r['t_rel'], float(np.median(Ln[max(ip - 20, 0):ip + 20])))
            res.setdefault(t['ph'], []).append(rec)
    out = {}
    for ph, rs in res.items():
        o = dict(n=len(rs))
        for kk in ('vot', 'fade'):
            v = np.array([r[kk] for r in rs if np.isfinite(r[kk])])
            o[kk + '_n'] = int(len(v))
            if len(v):
                o[kk + '_ms'] = [round(float(np.percentile(v, q)), 1) for q in (25, 50, 75)]
        out[ph] = o
        print(ph, o)
    json.dump(dict(real_men_sung_cv=out, note='M8 VOT and closure fade from audio; see docstring'),
              open(os.path.join(REN, 'm8_vot_reference.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
