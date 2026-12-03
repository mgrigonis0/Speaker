"""d74: the user's two words at Jaw 1 cm, today vs a candidate: the vowel's F1 / F2 on its middle half (Burg, as d73)
    python3 -I d74_words.py 'K=V,...'  -> printed and d74_words.json"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d74_model as M
import d74_listen as L
CASES = [('party', [(50, 0.4), (55, 0.6)], 'ii'), ('music', [(50, 0.4), (52, 0.4)], 'uu')]


def vowel_F(text, notes, v, p, sj):
    M.set_params({**p, 'SINGJAW': sj}); os.chdir(M.PROTO)
    try:
        art = M.SC.build(M.LY.parse(text, notes), M.v2.CPS); y, sr, _, _ = M.voice.sing(text, notes)
    finally:
        os.chdir(M.cwd)
    vt = art['vowel_targets']; i = [k for k, (t, w) in enumerate(vt) if w == v][0]; t0 = vt[i][0]
    t1 = vt[i + 1][0] if i + 1 < len(vt) else sum(d for m, d in notes)
    later = [a for k_, ph, a, b, pp in art['events'] if a > t0 + 1e-6]; t1 = min([t1] + later)
    import parselmouth
    s = parselmouth.Sound(np.asarray(y, float), sr); fm = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    q = 0.25 * (t1 - t0); ts = np.linspace(t0 + q, t1 - q, 25)
    return np.round(np.nanmedian([[fm.get_value_at_time(k, t) for k in (1, 2)] for t in ts], 0)).tolist()


if __name__ == '__main__':
    p = {k: float(v) for k, v in (kv.split('=') for kv in sys.argv[1].split(','))}; out = {}
    for text, notes, v in CASES:
        for sj in (0.0, 1.0):
            out['%s jaw %.1f' % (text, sj)] = {'today': vowel_F(text, notes, v, L.TODAY, sj), 'candidate': vowel_F(text, notes, v, p, sj)}
            print(text, sj, out['%s jaw %.1f' % (text, sj)], flush=True)
    json.dump(out, open(os.path.join(HERE, 'd74_words.json'), 'w'), indent=1)
