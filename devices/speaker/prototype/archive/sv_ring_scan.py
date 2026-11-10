"""Singer's formant ("ring") vs epilarynx width, judged by the full singer (2026-11-02).
sv_fit.py scored only F1-F4 frequencies and chose the widest epilarynx it was allowed (0.5 cm^2), which weakens the
ring (the singer's formant needs a narrow epilarynx re the pharynx: Sundberg 1974; Titze & Story 1997). Here, for each
epilarynx area (larynx 1.2 cm, hypopharynx +45 % as fitted): refit the five cardinal vowels' Story coefficients to the
singers' F1-F4 (sv_fit.fit_vowel), sing a e i o u at C3 through the articulated path (gate.sv_job), and compare band
levels (re the strongest band) with the VocalSet singers: rms dB error over 1-4 kHz and bands outside IQR+-3 dB.
Usage (from prototype/): python3 sv_ring_scan.py <epi_area>   -> ../renders/sv_ring_<epi>.json"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import articulate as AR, sv_fit as SF, gate as GT, sv_vowel_targets as VT

ea = float(sys.argv[1])
AR.LOWER.update(epi_area=ea, drop=1.2, widen=0.45, epi_tube=True)
T = json.load(open('../renders/sv_vowel_targets.json'))['summary']
q = json.load(open('story_q.json'))
ferr = {}
for c, v in SF.CARD.items():
    w = SF.W.copy()
    if v == 'uu':
        w[1] = 0.3
    x, cost = SF.fit_vowel(v, np.array(T[c]['F_median'], float), w, list(q[v]))
    AR.Q[v] = [float(z) for z in x]
    F = SF.formants4(*AR.vowel_area(v, 45))
    ferr[c] = np.round(100 * (F / np.array(T[c]['F_median']) - 1), 1).tolist()
r = GT.sv_job()
out = dict(epi_area=ea, formant_err_pct=ferr, bands_outside=r['sv_bands_outside'], rms_1_4k=r['sv_rms_1_4k'],
           levels=r['sv_levels'], detail=r['sv_detail'],
           q={v: AR.Q[v] for v in SF.CARD.values()})
print(json.dumps(out), flush=True)
json.dump(out, open(f'../renders/sv_ring_{ea}.json', 'w'), indent=1)
