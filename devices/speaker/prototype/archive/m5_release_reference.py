"""M5 - stop release from the audio (step 2 of HANDOFF, option A, derivable part). Measurement only, no model change.

Why: the first release measure (probe_consonants.py, +-10 ms window around the LABEL end, high-passed peak vs vowel rms)
read ~0 dB for real men against Massey's -15..-20 dB: the window caught the vowel onset. Here the release is found in the
AUDIO, not taken from the label.

Measure (same code for real and ours): x -> 4th-order Butterworth high-pass 1 kHz -> envelope = rms over 2 ms, 1 ms hop
(dB). In a window [label_end - 30 ms, label_end + 30 ms] around a CV stop's label end: floor = 10th percentile of the
envelope in the 30 ms before the window centre (closure); release = the 1 ms step with the largest envelope rise over
3 ms (dB) among steps where the envelope after exceeds floor + 10 dB; burst peak = max envelope in the 25 ms after the
release; level = peak dB re the following vowel's middle-50 % rms (full band, Massey's convention); rise = time from
10 % to 90 % of the peak amplitude (linear) before the peak; burst duration = time from release until the envelope
first falls 10 dB under the peak (cap 40 ms). Tokens whose release rise is < 10 dB are reported as 'no release found'.
Hand-picked conventions (not model numbers): 1 kHz, 2 ms / 1 ms, +-30 ms, 10 dB rise, 25 ms, 10 dB fall.
Real: NUS-48E men, sung, voiceless CV stops p t k (voiced stops carry voice in the closure and are not separable by
this step rule), files that passed the M4 alignment gate, label clock fixed by M4.label_scale.
Usage: python3 m5_release_reference.py   ->  ../renders/m5_release_reference.json
"""
import os, sys, json, glob
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')
import m4_consonant_reference as M4


def env_db(x, sr, fc=1000.0):
    xh = sosfilt(butter(4, fc, 'highpass', fs=sr, output='sos'), x)
    n2, hop = int(round(0.002 * sr)), int(round(0.001 * sr))
    c = np.concatenate([[0.0], np.cumsum(xh ** 2)])
    idx = np.arange(0, len(xh) - n2, hop)
    e = (c[idx + n2] - c[idx]) / n2
    return 10 * np.log10(e + 1e-14), idx / sr + 0.001, xh        # time of each frame = window centre


def lf_db(x, sr):
    xl = sosfilt(butter(4, [80.0, 500.0], 'bandpass', fs=sr, output='sos'), x)
    n2, hop = int(round(0.004 * sr)), int(round(0.001 * sr))
    c = np.concatenate([[0.0], np.cumsum(xl ** 2)])
    idx = np.arange(0, len(xl) - n2, hop)
    return 10 * np.log10((c[idx + n2] - c[idx]) / n2 + 1e-14)


def release(x, sr, t0, t_end, v0, v1, E=None, L=None):
    """x audio, [t0, t_end] label of the stop (s), vowel [v0, v1]. The label is NOT trusted for the release time (hand labels
    in singing put the burst 20-40 ms before the labelled start in many tokens, plots 2026-11-03): the release is the largest
    3 ms rise of the 1 ms HF envelope (>= 15 dB, post-rise 5 ms mean >= 12 dB over the pre-rise 10 ms median) anywhere in
    [t0 - 70 ms, t_end + 10 ms]. voiced_at_release: the 80-500 Hz level at the release is within 15 dB of its level in the
    following vowel (voicing already running, the burst rides on the voice)."""
    Edb, te, xh = E if E is not None else env_db(x, sr)
    n = min(len(Edb), len(L)); Edb, te, L = Edb[:n], te[:n], L[:n]
    ia, ib = np.searchsorted(te, t0 - 0.070), np.searchsorted(te, t_end + 0.010)
    ia = max(ia, 12)
    if ib + 30 >= n:
        return None
    va, vb = int((v0 + 0.25 * (v1 - v0)) * sr), int((v0 + 0.75 * (v1 - v0)) * sr)
    if vb - va < int(0.01 * sr) or vb > len(x):
        return None
    best, bi = 0.0, None
    for i in range(ia, ib):
        rise = Edb[i + 1] - Edb[i - 2]
        if rise > best and np.mean(Edb[i + 1:i + 6]) - np.median(Edb[i - 12:i - 2]) >= 12:
            best, bi = rise, i
    if bi is None or best < 15:
        return dict(found=False)
    vrms_db = 20 * np.log10(np.sqrt(np.mean(x[va:vb] ** 2)) + 1e-12)
    ivb = int(np.searchsorted(te, 0.5 * (v0 + v1)))
    vhf = np.median(Edb[max(ivb - 20, 0):ivb + 20])                     # vowel's own HF level
    j1 = min(bi + 25, n - 1)
    ip = bi + int(np.argmax(Edb[bi:j1 + 1]))
    pk = Edb[ip]
    amp = 10 ** (Edb[bi - 3:ip + 1] / 20)
    base, top = amp[0], 10 ** (pk / 20)
    r10, r90 = np.where(amp >= base + 0.1 * (top - base))[0], np.where(amp >= base + 0.9 * (top - base))[0]
    rise_ms = float(r90[0] - r10[0]) if len(r10) and len(r90) else float('nan')
    fall = np.where(Edb[ip:ip + 41] < pk - 10)[0]
    lv = np.median(L[max(ivb - 20, 0):ivb + 20])
    return dict(found=True, t_rel=float(te[bi]), dt_label_ms=1000 * float(te[bi] - t_end), dt_start_ms=1000 * float(te[bi] - t0),
                level_db=float(pk - vrms_db), re_vowel_hf_db=float(pk - vhf), step_db=float(best), rise_ms=rise_ms,
                dur_ms=float((ip - bi) + (fall[0] if len(fall) else 40)), voiced=bool(L[bi] > lv - 15))


def real():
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
        E = env_db(x, sr); L = lf_db(x, sr)
        for t in M4.tokens_of(seq):
            if t['ph'] in ('p', 't', 'k') and t['pos'] == 'CV' and t['vow'] is not None:
                r = release(x, sr, t['t0'], t['t1'], t['vow'][0], t['vow'][1], E, L)
                if r is not None:
                    res.setdefault(t['ph'], []).append(r)
    return res


def summ(rs):
    ok = [r for r in rs if r.get('found')]
    out = dict(n=len(rs), found=len(ok), voiced_share=round(float(np.mean([r['voiced'] for r in ok])), 2) if ok else None)
    for k in ('level_db', 're_vowel_hf_db', 'rise_ms', 'dur_ms', 'dt_start_ms', 'dt_label_ms', 'step_db'):
        v = np.array([r[k] for r in ok if np.isfinite(r[k])])
        if len(v):
            out[k] = [round(float(np.percentile(v, q)), 1) for q in (25, 50, 75)]
    return out


def main():
    res = real()
    out = {ph: summ(v) for ph, v in res.items()}
    for ph, s in out.items():
        print(ph, s)
    json.dump(dict(real_men_sung_cv=out, note='M5 release from audio; see docstring'),
              open(os.path.join(REN, 'm5_release_reference.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
