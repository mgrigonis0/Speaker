"""d51 (from d48_nasfit): vowel-normalised. nasal murmurs of sung V-C-V items (aa / iy / uw x m / n / ng, 0.5 s notes at MIDI 45 and 50) under an
environment, against the singers' average murmur spectra (research/runs/d48/ltas.json, NUS + GTSinger men sung):
the murmur's 0.05-4 kHz shape (40 ms Welch re its own mean, as d48_ltas) in bands 0.05-0.5 / 0.5-1 / 1-1.5 / 1.5-2 /
2-3 / 3-4 kHz minus the singers' (mean of NUS and GT), its rms; the murmur's Burg F2; the 50-400 Hz level re the
vowel's; F2 at 90 / 95 % of the vowel before the nasal re its middle.
    python3 d48_nasfit.py 'ENV=1 ...' ...       one line per setting"""
import os, sys, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'research', 'runs', 'd48')  # ltas files live here
BANDS = [(50, 500), (500, 1000), (1000, 1500), (1500, 2000), (2000, 3000), (3000, 4000)]
ONE = r'''
import os, sys, json, numpy as np
sys.path.insert(0, %r); os.environ.setdefault('SUITE_SET', '3')
import line_probe as LP, score as SC, lyrics as LY, parselmouth
from scipy.signal import welch
FG = np.arange(50, 4000, 25.0)
v, V, c, C, midi = sys.argv[1:6]; midi = float(midi)
txt = 'a[%%s] c[%%s %%s]' %% (V, C, V); N = [(midi, 0.5), (midi, 0.5)]
y, fs, art = LP.render_ours(txt, N); y = np.nan_to_num(np.asarray(y, float))
notes, vt, ev, Te = SC.timeline(LY.parse(txt, N)); e = sorted(ev, key=lambda e: e[2])[0]
a0, b0 = vt[0][0], e[2]; ma, mb = e[2], e[3]
seg = y[int((ma + 0.2 * (mb - ma)) * fs):int((mb - 0.2 * (mb - ma)) * fs)]; n = int(0.04 * fs)
f, P = welch(seg, fs, nperseg=min(n, len(seg)), noverlap=min(n, len(seg)) // 2)
d = 10 * np.log10(np.interp(FG, f, P) + 1e-20); d = d - d.mean()
vs = y[int((a0 + 0.3 * (b0 - a0)) * fs):int((a0 + 0.7 * (b0 - a0)) * fs)]
fv, Pv = welch(vs, fs, nperseg=n, noverlap=n // 2)
dv = 10 * np.log10(np.interp(FG, fv, Pv) + 1e-20); dv = dv - dv.mean()
lo = lambda ff, PP: 10 * np.log10(PP[(ff >= 50) & (ff < 400)].sum() + 1e-20)
fm = parselmouth.Sound(y / (np.abs(y).max() + 1e-9), fs).to_formant_burg(0.005, 5, 5000)
F2m = float(np.nanmedian([fm.get_value_at_time(2, t) for t in np.linspace(ma + 0.2 * (mb - ma), mb - 0.2 * (mb - ma), 10)]))
g = lambda q: fm.get_value_at_time(2, a0 + q * (b0 - a0))
print('JSON' + json.dumps(dict(ltas=d.tolist(), vltas=dv.tolist(), F2m=F2m, low=lo(f, P) - lo(fv, Pv), d90=g(0.9) - g(0.5), d95=g(0.95) - g(0.5))))
''' % HERE
ITEMS = [(v, V, c, C, m) for v, V in (('aa', 'AA1'), ('iy', 'IY1'), ('uw', 'UW1')) for c, C in (('m', 'M'), ('n', 'N'), ('ng', 'NG')) for m in ('45', '50')]


def run(envs):
    env = dict(os.environ); env.update(dict(kv.split('=', 1) for kv in envs.split()))
    procs = [subprocess.Popen([sys.executable, '-c', ONE] + list(it), env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for it in ITEMS[:2]]
    res = []; q = list(ITEMS[2:]); run_ = list(zip(ITEMS[:2], procs))
    while run_:
        it, p = run_.pop(0); o = p.communicate()[0]
        for l in o.splitlines():
            if l.startswith('JSON'): res.append((it, json.loads(l[4:])))
        if q:
            nx = q.pop(0); run_.append((nx, subprocess.Popen([sys.executable, '-c', ONE] + list(nx), env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)))
    return res


if __name__ == '__main__':
    L = json.load(open(os.path.join(OUT, 'ltas.json'))); FG = np.array(L['f'])
    bandv = lambda d: np.array([np.mean(np.asarray(d)[(FG >= a) & (FG < b)]) for a, b in BANDS])
    ref = {p: 0.5 * (bandv(L['ltas']['nus'][p]) + bandv(L['ltas']['gt'][p])) for p in ('m', 'n', 'ng')}
    LV = json.load(open(os.path.join(OUT, 'ltas_v3.json')))
    vref = {v: 0.5 * (bandv(LV['ltas']['nus'][v]) + bandv(LV['ltas']['gt'][v])) for v in ('aa', 'iy', 'uw')}
    for envs in sys.argv[1:]:
        res = run(envs); print('==', envs or 'defaults')
        allerr = []
        for p in ('m', 'n', 'ng'):
            R = [r for it, r in res if it[2] == p]
            if not R: continue
            b = np.mean([(bandv(r['ltas']) - bandv(r['vltas'])) - (ref[p] - vref[it[0]]) for it, r in res if it[2] == p], 0); allerr += list(b)
            print('  %-2s (murmur-vowel) re singers' %s | F2 murmur %4.0f | low re vowel %+.1f | F2 90/95 %+.0f / %+.0f' % (
                p, ' '.join('%+5.1f' % x for x in b), np.nanmedian([r['F2m'] for r in R]), np.median([r['low'] for r in R]),
                np.nanmedian([r['d90'] for r in R]), np.nanmedian([r['d95'] for r in R])))
        print('  rms %.2f' % np.sqrt(np.mean(np.square(allerr))))
