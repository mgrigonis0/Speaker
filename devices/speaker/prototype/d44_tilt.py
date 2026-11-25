"""d44: the voice source's tilt read through the formants, so that a bigger or smaller vocal tract does not bias it:
for sung vowels >= 0.15 s, the middle 60 ms: H1 (dB, the harmonic at f0), A1 / A2 / A3 (the strongest harmonic within
F1 / F2 / F3 +- max(f0, 150 Hz)); H1-H2, H1-A1, A1-A2, A1-A3 (uncorrected: compare like vowels at like f0).
    python3 d44_tilt.py nus gt ours:D43C      (singers: men, plain singing)
    python3 d44_tilt.py env TAG 'ENV=..'      our V-C-V-style held vowels aa / iy / uw at G3 under an environment"""
import os, sys, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parselmouth


def harm(s, sr, f0, F):
    w = s * np.hanning(len(s)); n = 1 << int(np.ceil(np.log2(len(s) * 4)))
    X = 20 * np.log10(np.abs(np.fft.rfft(w, n)) + 1e-12); fq = np.fft.rfftfreq(n, 1 / sr)
    def peak(lo, hi):
        m = (fq >= lo) & (fq <= hi); return X[m].max() if m.any() else np.nan
    H1 = peak(0.8 * f0, 1.2 * f0); H2 = peak(1.8 * f0, 2.2 * f0)
    bw = max(f0, 150.0)
    A = [peak(Fi - bw, Fi + bw) if Fi == Fi else np.nan for Fi in F]
    return dict(h1h2=H1 - H2, h1a1=H1 - A[0], a1a2=A[0] - A[1], a1a3=A[0] - A[2])


def measure_utt(u):
    x, sr = u['load'](); x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9)
    snd = parselmouth.Sound(x, sr); fm = snd.to_formant_burg(0.005, 5, 5000)
    pt = snd.to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=900)
    out = []
    for a, b, p in u['phones']:
        if p not in V or b - a < 0.15: continue
        t = 0.5 * (a + b); f0 = pt.get_value_at_time(t)
        if not f0 == f0: continue
        F = [fm.get_value_at_time(k, t) for k in (1, 2, 3)]
        s = x[int((t - 0.03) * sr):int((t + 0.03) * sr)]
        r = harm(s, sr, f0, F); r.update(ph=p, f0=f0, singer=u['singer'], mode=u['mode']); out.append(r)
    return out


V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
if __name__ == '__main__':
    import pandas as pd, d44_corpus as C
    if sys.argv[1] == 'env':
        import line_probe as LP
        tag = sys.argv[2]
        for kv in sys.argv[3:]: k, v = kv.split('='); os.environ[k] = v
        rows = []
        for v, A in (('aa', 'AA1'), ('iy', 'IY1'), ('uw', 'UW1'), ('eh', 'EH1'), ('ow', 'OW1')):
            y, fs, art = LP.render_ours('a[%s]' % A, [(float(os.environ.get('MIDI', '50')), 0.8)]); y = np.asarray(y, float)
            u = dict(load=lambda y=y, fs=fs: (y, fs), phones=[(0.35, 0.95, v)], singer=tag, mode='sung')
            rows += measure_utt(u)
        d = pd.DataFrame(rows); print(tag, d.groupby('ph')[['h1h2', 'h1a1', 'a1a2', 'a1a3']].median().round(1).to_string())
        if os.environ.get('TILT_OUT'): d.to_json(os.environ['TILT_OUT'], orient='records')
    else:
        rows = []
        for src in sys.argv[1:]:
            for u in C.utterances(src):
                if u['sex'] != 'M' or u['mode'] != 'sung': continue
                try: rows += [dict(r, src=src.split(':')[0]) for r in measure_utt(u)]
                except Exception: pass
        d = pd.DataFrame(rows)
        d = d[d.f0.between(120, 260)]
        g = d.groupby(['src', 'singer', 'ph'])[['h1h2', 'h1a1', 'a1a2', 'a1a3']].median().reset_index()
        print(g[g.ph.isin(['aa', 'iy', 'uw', 'eh', 'ow'])].groupby(['src', 'ph'])[['h1h2', 'h1a1', 'a1a2', 'a1a3']].median().round(1).to_string())
        d.to_parquet(os.path.join(HERE, '..', 'research', 'runs', 'd44', 'tilt.parquet'))
