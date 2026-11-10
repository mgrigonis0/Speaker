"""M7 - option B jet source: calibration and validation line. Renders a short line of fricative syllables with given jet efficiencies
and measures every consonant with the SAME code as the real singers (m4 measure_array), against the NUS-48E men (fit) and women
(held out) medians of M4.

Calibration (declared): alpha_d (obstacle / dipole) on the men's /s/ level re the vowel (M4 median -13.0 dB); alpha_q (free jet /
quadrupole) on the men's /f/ (-19.6 dB). Validation (not fitted): /sh/ (-9.5), /th/ (-17.9), /z/ (-10.1), centroids, and the women's
medians (held out).
Usage (from prototype/): SPEAKER_JET_AD=.. SPEAKER_JET_AQ=.. python3 m7_jet_calibrate.py TAG   -> ../renders/m7_<TAG>.json (+ wav)
"""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')
TEXT = 'see sue fee shoe zoo thee see sue'
NOTES = [(48, 0.80)] * 8
CM = ['dur', 'lev', 'min', 'hf', 'centroid', 'peak_hf', 'voiced']


def render(tag):
    import singer as S, lyrics as LY, score as SC
    art = SC.build(LY.parse(TEXT, NOTES), S.CPS)
    y, log = S.sing(None, P0=5.7, art=art)
    S.save(y, 'm7_%s.wav' % tag)
    meta = dict(notes=[list(n) for n in art['notes']], events=[[k, ph, float(a), float(b), p] for k, ph, a, b, p in art['events']])
    return os.path.join(REN, 'm7_%s.wav' % tag), meta


def measure(wav, meta):
    import spectro_compare as SCMP, m4_consonant_reference as M4
    sr, x = M4.read_wav(wav)
    seq, ts = SCMP.ours_seq(meta)
    recs, _ = M4.measure_array(x, sr, seq, 'ours', 'sung', check_align=False)
    return recs


def main():
    tag = sys.argv[1]
    wav, meta = render(tag)
    recs = measure(wav, meta)
    ref = json.load(open(os.path.join(REN, 'm4_consonant_reference.json')))
    out = dict(alpha_d=os.environ.get('SPEAKER_JET_AD'), alpha_q=os.environ.get('SPEAKER_JET_AQ'), phones={})
    for ph in ('s', 'f', 'sh', 'z', 'th', 'dh', 'zh'):
        r = [x for x in recs if x['ph'] == ph]
        if not r:
            continue
        row = dict(n=len(r))
        for k in CM:
            row[k] = round(float(np.nanmedian([x[k] for x in r])), 2)
        for sex in ('male', 'female'):
            e = ref[sex].get('%s|all|sung' % ph)
            if e:
                row['ref_' + sex] = {k: [round(e[k]['p25'], 1), round(e[k]['med'], 1), round(e[k]['p75'], 1)] for k in ('lev', 'hf', 'centroid')}
        out['phones'][ph] = row
        print(tag, ph, 'n', len(r), 'lev %.1f hf %.1f centroid %.0f' % (row['lev'], row['hf'], row['centroid']),
              '| men', row.get('ref_male', {}).get('lev'), 'centroid', row.get('ref_male', {}).get('centroid'))
    json.dump(out, open(os.path.join(REN, 'm7_%s.json' % tag), 'w'), indent=1)


if __name__ == '__main__':
    main()
