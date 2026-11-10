"""M9 - fit of GL_READD (score.py, SPEAKER_GLOT=1) to the NUS men's sung /t/ VOT (M8: 46.9 ms), /p/ (23.9) and /k/ (39.4)
held out. Renders a short line of CV syllables and measures release and VOT with the SAME code as the real singers
(m5_release_reference.release, m8_vot_reference.vot_of).
Usage (from prototype/): SPEAKER_GLOT=1 SPEAKER_GL_READD=.. [other switches] python3 m9_vot_fit.py TAG -> ../renders/m9_<TAG>.json
"""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')
TEXT = 'a two a pay a key a ten a pan a can a tea'
NOTES = [(48, 0.45)] * 14


def main():
    tag = sys.argv[1]
    import singer as S, lyrics as LY, score as SC
    import m4_consonant_reference as M4, m5_release_reference as M5, m8_vot_reference as M8
    art = SC.build(LY.parse(TEXT, NOTES), S.CPS)
    y, log = S.sing(None, P0=5.7, art=art)
    S.save(y, 'm9_%s.wav' % tag)
    sr, x = M4.read_wav(os.path.join(REN, 'm9_%s.wav' % tag))
    E = M5.env_db(x, sr); L = M5.lf_db(x, sr); te = E[1]; n = min(len(te), len(L)); te, Ln = te[:n], L[:n]
    ts = np.r_[0.0, np.cumsum([d for m, d in art['notes']])]
    out = {}
    for k, ph, a, b, p in art['events']:
        if p not in ('P', 'T', 'K'):
            continue
        j = int(np.searchsorted(ts, b + 1e-6))            # the note the release falls in: its vowel follows the stop
        v0, v1 = b + 0.03, ts[min(j, len(ts) - 1)] - 0.03
        r = M5.release(x, sr, a, b, v0, v1, E, L)
        if not r or not r.get('found'):
            out.setdefault(ph, []).append(dict(found=False)); continue
        ivb = int(np.searchsorted(te, 0.5 * (v0 + v1))); lv = float(np.median(Ln[max(ivb - 20, 0):ivb + 20]))
        out.setdefault(ph, []).append(dict(found=True, vot=M8.vot_of(Ln, te, r['t_rel'], lv), level_db=r['level_db'],
                                           dur_ms=r['dur_ms'], rise_ms=r['rise_ms'], t_rel_vs_event_ms=1000 * (r['t_rel'] - b)))
    for ph, rs in out.items():
        print(tag, ph, rs)
    json.dump(dict(gl_readd=os.environ.get('SPEAKER_GL_READD'), tokens=out), open(os.path.join(REN, 'm9_%s.json' % tag), 'w'), indent=1)


if __name__ == '__main__':
    main()
