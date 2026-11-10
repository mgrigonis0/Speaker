"""M6 - velum as a vibrating membrane (Dang et al. 2016): does it give the closure voice bar? Measurement of our own render with
the membrane OFF and ON (singer.VEL_MEM), same code as the real-data reference (m4 measure_array via spectro_compare).

1. Closure depth / level per consonant, OFF vs ON, against the men's sung reference (M4): b -26.5, d -17.7, g -25.9 dB re vowel
   (token minimum), the voiceless stops -30...-40.
2. Validation of the element itself against what the PAPER MEASURED (not fitted here): the ratio of nasal to oral pressure
   (NP/OP) across the membrane in a voiced closure and in a vowel. The paper (Sec. III E, Fig. 11, subject 2): ~20 dB below 1 kHz
   for non-nasal sounds, 'slightly greater than 30 dB at about 2.5 kHz' (Fig. 6c); voice-bar /b/ curve between about -10 and -22 dB.
3. Vowels: ON vs OFF level difference (the membrane also carries the vowel into the nose: the paper's nostril level is 41-55 dB vs lips
   63-71 dB for vowels, Table IV).
Usage (from prototype/): python3 m6_velum_check.py   -> ../renders/m6_velum_check.json, wavs harness_velOFF/ON
"""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')
import singer as S
import spectro_compare as SCMP
import m4_consonant_reference as M4

FS = 44100


def run(tag, on):
    S.VEL_MEM = on
    S.MEM_REC = [] if on else None
    wav, meta = SCMP.render_ours(tag)
    recs, x, sr, ts = SCMP.measure_ours(wav, meta)
    rec = None
    if on:
        rec = np.concatenate(S.MEM_REC, 0)
    S.VEL_MEM = False; S.MEM_REC = None
    return wav, meta, recs, x, sr, rec


def band_db(p, f0, f1, sr=FS):
    n = len(p)
    X = np.abs(np.fft.rfft(p * np.hanning(n))) ** 2
    f = np.fft.rfftfreq(n, 1 / sr)
    m = (f >= f0) & (f < f1)
    return 10 * np.log10(np.sum(X[m]) + 1e-30)


def npop(rec, t0, t1, edges=((60, 300), (300, 1000), (1000, 2000), (2000, 3000))):
    a, b = int(t0 * FS), int(t1 * FS)
    po, pn = rec[a:b, 0], rec[a:b, 1]
    return {'%d-%d' % e: round(band_db(pn, *e) - band_db(po, *e), 1) for e in edges}


def cached_off():
    """reuse the OFF render of the previous run (same code path, renders/harness_velOFF.*)"""
    wav = os.path.join(REN, 'judge_harness_velOFF.wav'); meta = json.load(open(os.path.join(REN, 'harness_velOFF.json')))
    recs, x, sr, ts = SCMP.measure_ours(wav, meta)
    return wav, meta, recs, x, sr, None


def main():
    import pickle
    CP = '/tmp/m6_on.pkl'
    off = cached_off() if os.path.exists(os.path.join(REN, 'harness_velOFF.json')) else run('velOFF', False)
    on = pickle.load(open(CP, 'rb')) if os.path.exists(CP) else run('velON', True)
    pickle.dump(on, open(CP, 'wb'))
    meta = on[1]
    out = dict(phones={}, npop={})
    print('%-4s %2s | %-26s | %-26s | men sung (median)' % ('ph', 'n', 'min dB re vowel  OFF -> ON', 'level dB re vowel OFF -> ON'))
    ref = json.load(open(os.path.join(REN, 'm4_consonant_reference.json')))
    for ph in M4.PHONES:
        ro = [r for r in off[2] if r['ph'] == ph]; rn = [r for r in on[2] if r['ph'] == ph]
        if not ro:
            continue
        e = ref['male'].get('%s|all|sung' % ph)
        f = lambda rs, k: float(np.nanmedian([r[k] for r in rs]))
        out['phones'][ph] = dict(n=len(ro), min_off=f(ro, 'min'), min_on=f(rn, 'min'), lev_off=f(ro, 'lev'), lev_on=f(rn, 'lev'),
                                 ref_min=(e['min']['med'] if e else None))
        print('%-4s %2d | %8.1f -> %8.1f       | %8.1f -> %8.1f       | min %s lev %s' % (
            ph, len(ro), f(ro, 'min'), f(rn, 'min'), f(ro, 'lev'), f(rn, 'lev'),
            None if not e else round(e['min']['med'], 1), None if not e else round(e['lev']['med'], 1)))
    rec = on[5]
    for k, ph, a, b, p in meta['events']:
        if p in ('B', 'D', 'T', 'N', 'M') or p == 'DH':
            if b - a >= 0.02:
                m = 0.25 * (b - a)
                out['npop']['%s %.2f-%.2f' % (p, a, b)] = npop(rec, a + m, b - m)
    # vowel: middle of the first sung vowel (after the R at 0.278)
    ts = np.r_[0.0, np.cumsum([d for m_, d in meta['notes']])]
    out['npop']['vowel note1'] = npop(rec, ts[0] + 0.35, ts[1] - 0.15)
    for k, v in out['npop'].items():
        print('NP/OP dB  %-18s' % k, v)
    # level of the whole render in vowels, ON vs OFF
    n = min(len(off[3]), len(on[3]))
    d = 20 * np.log10(np.sqrt(np.mean(on[3][:n] ** 2)) / np.sqrt(np.mean(off[3][:n] ** 2)))
    out['whole_level_change_db'] = round(float(d), 2)
    print('whole-render level ON - OFF: %.2f dB' % d)
    json.dump(out, open(os.path.join(REN, 'm6_velum_check.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
