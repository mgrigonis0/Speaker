"""d58 (Routine 2): where does the harsh s come from? Men sung, singers (GTSinger 48 kHz + NUS 44.1 kHz) vs ours.
1. s spectrum: the middle half of each voiceless s (>= 60 ms), Welch PSD, band levels re its own 4-8 kHz band (shape)
   and re the next vowel's whole level (loudness); the next vowel's band levels re its 0.1-1 kHz (is the whole voice too
   bright, or only the s?).
2. s onset: 2-8 kHz envelope (1 ms): rise (ms from -20 dB to -3 dB of the s middle level), overshoot (max of the first
   20 ms re the middle: a burst-like spike), by what comes before (sil, vowel, n, other).
    python3 d58_sspec.py [ours:TAG ...]   -> research/runs/d58/sspec_<src>.json"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.signal import butter, sosfiltfilt, welch
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd58'); os.makedirs(OUT, exist_ok=True)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
BANDS = [(1000, 2000), (2000, 4000), (4000, 6000), (6000, 8000), (8000, 10000), (10000, 12000), (12000, 16000), (16000, 20000)]
VB = [(100, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 12000), (12000, 16000), (16000, 20000)]


def blev(f, P, bands):
    return [10 * np.log10(np.sum(P[(f >= a) & (f < b)]) + 1e-20) for a, b in bands]


def env(y, h):
    n = len(y) // h; return 10 * np.log10(np.mean(y[:n * h].reshape(n, h) ** 2, 1) + 1e-14)


def measure(src, only=None):
    import d44_corpus as C
    R = dict(shape=[], loud=[], vowel=[], onset=[], f=None, psd=[], vpsd=[], ids=[])
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        if only and u['id'].split('/')[-1] not in only: continue
        ph = u['phones']
        if not any(p[2] == 's' for p in ph): continue
        try:
            x, sr = u['load'](); x = np.asarray(x, float)
        except Exception: continue
        if sr < 40000: continue
        h = int(0.001 * sr)
        Eh = env(sosfiltfilt(butter(4, [2000, 8000], 'band', fs=sr, output='sos'), x), h)
        El = env(sosfiltfilt(butter(4, [100, 1000], 'band', fs=sr, output='sos'), x), h)
        for i, (a0, b0, p0) in enumerate(ph):
            if p0 != 's' or b0 - a0 < 0.06: continue
            nv = [q for q in ph[i + 1:i + 4] if q[2] in VOW] or [q for q in ph[max(0, i - 3):i] if q[2] in VOW][::-1]
            if not nv: continue
            v0, v1 = nv[0][0], nv[0][1]
            if v1 - v0 < 0.06: continue
            im = int(0.5 * (a0 + b0) * 1000); iv = int(0.5 * (v0 + v1) * 1000)
            if np.mean(El[im - 5:im + 5]) > np.mean(El[iv - 15:iv + 15]) - 15: continue     # voiced: a z really
            s = x[int((a0 + 0.25 * (b0 - a0)) * sr):int((b0 - 0.25 * (b0 - a0)) * sr)]
            vm = 0.5 * (v0 + v1); v = x[int((vm - 0.03) * sr):int((vm + 0.03) * sr)]
            if len(s) < 1024 or len(v) < 1024: continue
            f, P = welch(s, sr, nperseg=1024); _, Pv = welch(v, sr, nperseg=1024)
            if f[-1] < 20000: continue
            L = blev(f, P, BANDS); ref = 10 * np.log10(np.sum(P[(f >= 4000) & (f < 8000)]) + 1e-20)
            vtot = 10 * np.log10(np.sum(Pv) + 1e-20); LV = blev(f, Pv, VB)
            R['shape'].append([l - ref for l in L]); R['loud'].append([l - vtot for l in L])
            R['vowel'].append([l - LV[0] for l in LV[1:]])
            g = np.interp(np.arange(0, 20001, 100), f, 10 * np.log10(P + 1e-20) - ref); R['psd'].append(g.tolist())
            gv = np.interp(np.arange(0, 20001, 100), f, 10 * np.log10(Pv + 1e-20) - 10 * np.log10(np.sum(Pv[(f >= 100) & (f < 1000)]) + 1e-20)); R['vpsd'].append(gv.tolist())
            # onset
            prev = ph[i - 1][2] if i > 0 else 'sil'
            pk = 'sil' if prev in ('sil', 'sp', '') else 'V' if prev in VOW else 'n' if prev == 'n' else 'C'
            mid = np.mean(Eh[im - 5:im + 5]); j0 = int((a0 - 0.03) * 1000); j1 = int((a0 + 0.04) * 1000)
            if j0 < 0 or j1 >= len(Eh): continue
            e = Eh[j0:j1] - mid
            k3 = np.where(e > -3)[0]
            if not len(k3): continue
            k3 = k3[0]; k20 = np.where(e[:k3] < -20)[0]
            rise = float(k3 - k20[-1]) if len(k20) else np.nan
            over = float(np.max(e[k3:k3 + 20]))
            R['onset'].append([rise, over, ['sil', 'V', 'n', 'C'].index(pk)]); R['ids'].append([u['id'], round(a0, 3), pk])
    return R


def summ(R):
    S = {}
    for k in ('shape', 'loud', 'vowel'):
        a = np.array(R[k]); S[k] = np.median(a, 0).round(1).tolist() if len(a) else []
    S['n'] = len(R['shape'])
    o = np.array(R['onset'])
    S['onset'] = {nm: dict(n=int((o[:, 2] == j).sum()), rise=float(np.nanmedian(o[o[:, 2] == j, 0])), over=float(np.nanmedian(o[o[:, 2] == j, 1])))
                  for j, nm in enumerate(['sil', 'V', 'n', 'C']) if len(o) and (o[:, 2] == j).sum()}
    S['psd'] = np.median(np.array(R['psd']), 0).round(1).tolist() if R['psd'] else []
    S['vpsd'] = np.median(np.array(R['vpsd']), 0).round(1).tolist() if R['vpsd'] else []
    return S


def get(src, only=None):
    fn = os.path.join(OUT, 'sspec_%s.json' % (src.replace(':', '_') + ('_' + '_'.join(only) if only else '')))
    if os.path.exists(fn) and not src.startswith('ours'): return json.load(open(fn))
    S = summ(measure(src, only)); json.dump(S, open(fn, 'w')); return S


if __name__ == '__main__':
    srcs = ['gt', 'nus'] + sys.argv[1:]
    for s in srcs:
        S = get(s)
        print('== %s  n %d' % (s, S['n']))
        print('  s shape re 4-8k : ' + ' '.join('%s %+5.1f' % ('%d-%dk' % (a // 1000, b // 1000), v) for (a, b), v in zip(BANDS, S['shape'])))
        print('  s re vowel      : ' + ' '.join('%+5.1f' % v for v in S['loud']))
        print('  vowel re 0.1-1k : ' + ' '.join('%s %+5.1f' % ('%d-%dk' % (a // 1000, b // 1000), v) for (a, b), v in zip(VB[1:], S['vowel'])))
        print('  onset           : ' + '  '.join('%s n%d rise %.0f ms over %+.1f dB' % (k, d['n'], d['rise'], d['over']) for k, d in S['onset'].items()))
