"""M15 (2026-11-04) - high-frequency content of stop releases: ours vs real singers vs VocalTractLab, one code.
Measure: in the 12 ms window [t_rel - 1 ms, t_rel + 11 ms] (Hann, 4096-point FFT), energy 10-20 kHz re energy 2-10 kHz, dB.
Release times: m5_release_reference.release (largest HF envelope rise) for real tokens; for ours and VTL,
m14_contact_check.releases on the score / segment stop times. Real: NUS-48E men, sung, CV stops, files passing the M4
alignment gate (all 96 NUS files: tools/fetch_nus_all_wavs.py). Hand-picked measure conventions: 10 / 2 / 20 kHz, 12 ms.
Finding (2026-11-04): singers' medians -13.5 .. -18.6 dB, VocalTractLab -10 .. -34, ours 0 .. +20: our releases carry
20-35 dB too much above 10 kHz, with or without the M14 seal (front-cavity ringing at 14-18 kHz; tube losses stop growing
above 8 kHz).
Usage (from prototype/): python3 m15_release_hf.py [TAG ...] [--vtl wav stops.json]  ->  ../renders/m15_release_hf.json"""
import os, sys, json, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')
import m4_consonant_reference as M4, m5_release_reference as M5, m14_contact_check as M14

STOPS = ('p', 't', 'k', 'b', 'd', 'g')


def hf_ratio(x, sr, t):
    a = int((t - 0.001) * sr); b = a + int(0.012 * sr)
    if a < 0 or b > len(x):
        return None
    X = np.abs(np.fft.rfft(x[a:b] * np.hanning(b - a), 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / sr)
    return float(10 * np.log10(X[(f >= 10000) & (f < 20000)].sum() / (X[(f >= 2000) & (f < 10000)].sum() + 1e-30) + 1e-12))


def real():
    ref = json.load(open(os.path.join(REN, 'm4_consonant_reference.json')))
    bad = {k for k, v in ref['alignment'].items() if v.get('excluded')}
    res = {}
    for w in sorted(glob.glob(os.path.join(M4.WAV, '*_sing_*.wav'))):
        base = os.path.basename(w)[:-4]
        if base.split('_')[0] not in M4.MALE or base in bad:
            continue
        sr, x = M4.read_wav(w); k = M4.label_scale(sr)
        seq = [(a * k, b * k, ph) for a, b, ph in M4.load_labels(os.path.join(M4.NUS, base + '.txt'))]
        E = M5.env_db(x, sr); L = M5.lf_db(x, sr)
        for t in M4.tokens_of(seq):
            if t['ph'] in STOPS and t['pos'] == 'CV' and t['vow'] is not None:
                r = M5.release(x, sr, t['t0'], t['t1'], t['vow'][0], t['vow'][1], E, L)
                if r and r.get('found'):
                    h = hf_ratio(x, sr, r['t_rel'])
                    if h is not None:
                        res.setdefault(t['ph'], []).append(h)
    return {k: dict(n=len(v), q=[round(float(np.percentile(v, q)), 1) for q in (25, 50, 75)]) for k, v in res.items()}


def ours(tag):
    meta = json.load(open(os.path.join(REN, 'harness_%s.json' % tag)))
    sr, x = M4.read_wav(os.path.join(REN, 'judge_harness_%s.wav' % tag))
    rel = M14.releases(x, sr, [(p, a, b) for k, ph, a, b, p in meta['events'] if k == 'stop'])
    return [dict(ph=r['ph'], t_rel=r['t_rel'], hf_db=round(hf_ratio(x, sr, r['t_rel']), 1)) for r in rel if r.get('found')]


if __name__ == '__main__':
    args = sys.argv[1:]
    fn = os.path.join(REN, 'm15_release_hf.json')
    out = json.load(open(fn)) if os.path.exists(fn) else {}
    if 'real' not in out:
        out['real'] = real()
    if '--vtl' in args:
        i = args.index('--vtl'); wav, st = args[i + 1], args[i + 2]; args = args[:i] + args[i + 3:]
        sr, x = M4.read_wav(wav)
        rel = M14.releases(x, sr, [tuple(z) for z in json.load(open(st))['stops']])
        out['vtl'] = [dict(ph=r['ph'], t_rel=r['t_rel'], hf_db=round(hf_ratio(x, sr, r['t_rel']), 1)) for r in rel if r.get('found')]
    for tag in args:
        out[tag] = ours(tag)
    json.dump(out, open(fn, 'w'), indent=1)
    for k, v in out.items():
        print(k, v)
