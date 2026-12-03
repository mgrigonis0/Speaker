"""d75: the user's line ("dance music christmas party" on his take's pitches) per note, dB re the line's median note,
at Jaw 0 / 1 cm, today vs a candidate.   python3 -I d75_user.py 'LINE_FINAL=..,LINE_HILOUD=..'"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'd74'))
import d74_model as M
TEXT = "dance music christmas party"; NOTES = [(50, .4), (41, .4), (38, .4), (43, .4), (45, .4), (48, .4), (55, 1.0)]


def levels(p, sj):
    M.set_params({**p, 'SINGJAW': sj}); os.chdir(M.PROTO)
    try:
        y, sr, art, _ = M.voice.sing(TEXT, NOTES)
    finally:
        os.chdir(M.cwd)
    y = np.asarray(y, float); ed = np.r_[0.0, np.cumsum([d for m, d in art['notes']])]; vts = [t for t, v in art['vowel_targets']]; out = []
    for i, (m, d) in enumerate(NOTES):
        a, b = ed[i], ed[i + 1]; t0 = next((t for t in vts if a - 1e-6 <= t < b), a); t1 = min(b, t0 + d); q = 0.2 * (t1 - t0)
        out.append(10 * np.log10(np.mean(y[int((t0 + q) * sr): int((t1 - q) * sr)] ** 2)))
    return np.round(np.array(out) - np.median(out), 1).tolist()


if __name__ == '__main__':
    p = {k: float(v) for k, v in (kv.split('=') for kv in sys.argv[1].split(','))}; out = {}
    for sj in (0.0, 1.0):
        out['jaw %.1f' % sj] = {'today': levels({'LINE_FINAL': 0.0, 'LINE_HILOUD': 0.0}, sj), 'candidate': levels(p, sj)}
        print(sj, out['jaw %.1f' % sj], flush=True)
    json.dump(out, open(os.path.join(HERE, 'd75_user.json'), 'w'), indent=1)
