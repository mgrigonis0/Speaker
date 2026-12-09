"""lr1 stage C check: the rendered copy and today's rules against the original, per vowel (the middle half's mean WORLD
envelope, 0.15-5 kHz on a 1/12-octave grid, a straight line in log-frequency taken out): shape error, dB rms. Times:
the engine's note starts are the real vowel onsets (prep.py), so each render's vowel k is found through those anchors.
    python3 -I compare.py SINGER..."""
import os, sys, pickle
import numpy as np, soundfile as sf, pyworld as pw
from scipy.signal import resample_poly
HERE = os.path.dirname(os.path.abspath(__file__))
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split()); FS = 24000
G = 150 * 2 ** (np.arange(0, 60) / 12); G = G[G < 5000]


def env(y, sr):
    y = resample_poly(y, FS, sr).astype(np.float64) if sr != FS else y.astype(np.float64)
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=1000, frame_period=5.0); sp = pw.cheaptrick(y, f0, t, FS)
    return 10 * np.log10(sp + 1e-20), f0


def shape(e):
    f = np.linspace(0, FS / 2, e.shape[0]); v = np.interp(G, f, e); A = np.c_[np.ones(len(G)), np.log2(G)]
    return v - A @ np.linalg.lstsq(A, v, rcond=None)[0]


def run(singer):
    R = pickle.load(open('/home/claude/data/lr/%s.pkl' % singer, 'rb'))
    vow = [q for q in R['ph'] if q[0] in VOW]; notes = R['notes']
    te = np.r_[0.0, np.cumsum([d for _, d in notes])]; tr = np.r_[R['ph'][0][2], [v[2] for v in vow[1:]], vow[-1][3] + 0.1]
    Sr, _ = env(np.asarray(R['y'], float), FS)
    out = {}
    for tag in ('copy', 'today'):
        f = os.path.join(HERE, 'listen', '%s_copy%s.wav' % (singer, '' if tag == 'copy' else '_today'))
        y, sr = sf.read(f); S, _ = env(y, sr); errs = []
        for v in vow:
            a, b = v[2] + (v[3] - v[2]) / 4, v[3] - (v[3] - v[2]) / 4
            ea, eb = np.interp([a, b], tr, te)
            r = shape(Sr[int(a / 0.005):int(b / 0.005)].mean(0)); o = shape(S[int(ea / 0.005):int(eb / 0.005)].mean(0))
            errs.append(np.sqrt(np.mean((r - o) ** 2)))
        out[tag] = errs
    print('%s: vowel shape error vs the original, dB (median over 10 vowels): today %.2f  copy %.2f  | per vowel today %s | copy %s' % (
        singer, np.median(out['today']), np.median(out['copy']), ' '.join('%.1f' % e for e in out['today']), ' '.join('%.1f' % e for e in out['copy'])), flush=True)


if __name__ == '__main__':
    for s in sys.argv[1:]: run(s)
