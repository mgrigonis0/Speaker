"""d82: her breath by her own size (SPEAKER_BREATH_FLEN=1) against VocalSet's women's voice quality (d79's targets and
loss: H1-H2, H1-A3, CPP on a / e / o, low and high bands), with her folds as d79 chose (B) and as before d79 (d36):
which part of d78's "too bright, too clean" was the pressure? Fit women 1-7 and held-out 8-9.
    python3 -I d82_breath.py  -> d82_breath.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd79'))
import d79_search as S
B = {'XR1': 0.0223, 'XR2': 0.0604, 'CHINK': 1.341, 'PHI': 41.71, 'SKEW': 0.0}       # d79's B (her default now)
OLD = dict(S.TODAY)                                                                # d36's female folds
fit = S.women(S.FIT); held = {k: (v[0], fit[k][1]) for k, v in S.women(S.HELD).items() if k in fit}
out = {}
for name, folds, flen in [('B_oldbreath', B, '0'), ('B_newbreath', B, '1'), ('d36_newbreath', OLD, '1'), ('d36_oldbreath', OLD, '0')]:
    os.environ['SPEAKER_BREATH_FLEN'] = flen
    lf, det = S.evaluate(folds, fit); lh, _ = S.evaluate(folds, held)
    out[name] = dict(fit=round(lf, 3), held=round(lh, 3), det=det); print(name, out[name]['fit'], out[name]['held'], flush=True)
json.dump(dict(target=fit, rows=out), open(os.path.join(HERE, 'd82_breath.json'), 'w'), indent=1)
