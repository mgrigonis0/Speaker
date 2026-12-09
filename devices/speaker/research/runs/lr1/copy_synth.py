"""lr1 stage C: copy synthesis. Our engine sings a real singer's line with the real singer's controls:
  - timing: one note per syllable, each starting at the real vowel's onset (prep.py)
  - pitch: the real f0 (the engine's pitch path bypassed: voice.sing_motor's f0), mapped through the note anchors
  - posture: where no consonant holds the tract, the inverted postures (invert.py) at the mapped real time
  - loudness: the lung pressure follows the real level (dB re its median, 8.5 dB per doubling of pressure)
Each part can be switched off (COPY="f0,x,pl"), so the copy can be heard part by part.
    python3 -I copy_synth.py SINGER OUT.wav  -> the copy; also writes OUT with _today.wav (today's rules, same notes)"""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
sys.path.insert(0, PROTO)


def main(singer, out):
    R = pickle.load(open('/home/claude/data/lr/%s.pkl' % singer, 'rb')); os.environ['V2_BODY'] = R['sex']
    os.chdir(PROTO)
    import cfg, voice, score as SC, v2
    from scipy.io import wavfile
    parts = os.environ.get('COPY', 'f0,x,pl').split(',')
    cps = v2.CPS; notes = [tuple(n) for n in R['notes']]
    # engine time (note starts) <-> real time (the first phone's onset, then each vowel's onset)
    vow = [q for q in R['ph'] if q[0] in ('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())]
    te = np.r_[0.0, np.cumsum([d for _, d in notes])]
    tr = np.r_[R['ph'][0][2], [v[2] for v in vow[1:]], vow[-1][3] + 0.1]
    def to_real(t): return np.interp(t, te, tr)
    f0r = R['f0']; vr = f0r > 0; tr_f = np.arange(len(f0r)) * 0.005
    lf = np.interp(tr_f, tr_f[vr], np.log(f0r[vr]))                  # voiced gaps filled
    y_today, sr, _, _ = voice.sing(R['text'], notes)
    if 'x' in parts:
        I = pickle.load(open('/home/claude/data/lr/inv_%s.pkl' % singer, 'rb')); ti, xi = I['t'], I['x']
        def hook(x, free, cps_):
            te_f = np.arange(len(x)) / cps_; trf = to_real(te_f); out = np.array(x, float)
            k = np.searchsorted(ti, trf); k = np.clip(k, 1, len(ti) - 1)
            near = np.minimum(np.abs(ti[k] - trf), np.abs(ti[k - 1] - trf)) < 0.015
            g = np.convolve(free.astype(float), np.ones(4) / 4, 'same') * near
            for j in range(xi.shape[1]): out[:, j] = (1 - g) * out[:, j] + g * np.interp(trf, ti, xi[:, j])
            return out
        SC.X_HOOK = hook
    M = voice.plan(R['text'], notes)
    art0 = SC.body_geometry(M); nf = len(art0['lens'])
    f0 = None
    if 'f0' in parts:
        f0 = np.exp(np.interp(to_real(np.arange(nf) / cps), tr_f, lf))
    if 'pl' in parts:
        n = int(0.02 * 24000); yr = R['y']; e = np.array([np.sqrt(np.mean(yr[i:i + n] ** 2)) for i in range(0, len(yr) - n, n // 2)])
        te_e = np.arange(len(e)) * (n // 2) / 24000; db = 20 * np.log10(e + 1e-9); ref = np.median(db[db > db.max() - 30])
        def pl_hook(Pl):
            ts = np.arange(len(Pl)) / v2.FS; d_ = np.interp(to_real(ts), te_e, db) - ref
            return Pl * np.clip(2 ** (d_ / 8.5), 0.5, 1.6)
        SC.PL_HOOK = pl_hook
    y, sr, art = voice.sing_motor(M, f0=f0)
    y = np.asarray(y, float); y /= np.abs(y).max() + 1e-9; yt = np.asarray(y_today, float); yt /= np.abs(yt).max() + 1e-9
    wavfile.write(out, sr, (0.8 * y * 32767).astype(np.int16))
    wavfile.write(out.replace('.wav', '_today.wav'), sr, (0.8 * yt * 32767).astype(np.int16))
    from scipy.signal import resample_poly
    yo = R['y'][int(max(0, R['start'] - 0.05) * 24000):]; yo = yo / (np.abs(yo).max() + 1e-9)
    wavfile.write(out.replace('.wav', '_original.wav'), 24000, (0.8 * yo * 32767).astype(np.int16))
    print(singer, 'copy %.2f s, today %.2f s, original %.2f s' % (len(y) / sr, len(yt) / sr, len(yo) / 24000), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
