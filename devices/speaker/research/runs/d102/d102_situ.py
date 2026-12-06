"""d102b: the spectrum by situation, without alignment: each 10 ms frame is classed by its own sound -
  vowel_hold  voiced, within 8 dB of the loudest frame in +-150 ms, steady (spectral flux low)
  vowel_on    the first 60 ms of voicing after >= 40 ms unvoiced (a consonant's release into the vowel)
  vowel_off   the last 60 ms of voicing before >= 40 ms unvoiced (into a consonant)
  voiced_low  voiced, 10-30 dB below the local loudest (nasals, l r w, voiced closures)
  noise       unvoiced, 4-8 kHz above 1/4 of the frame's energy, within 40 dB of the file's loudest (s sh f th ch, bursts)
 and the band balance (weight / body / presence / ring / air re the class total) and the tilt per class.
    python3 -I d102_situ.py real | ours"""
import os, sys, glob, json
import numpy as np, parselmouth
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from d102_ltas import BANDS
CL = ('vowel_hold', 'vowel_on', 'vowel_off', 'voiced_low', 'noise')


def frames(y, sr):
    y = np.asarray(y, float); y = y if y.ndim == 1 else y.mean(1); y = y / (np.abs(y).max() + 1e-12)
    p = parselmouth.Sound(y, float(sr)).to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=1000)
    f0 = p.selected_array['frequency']; tp = p.xs(); n = 1024; w = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / sr)
    X = []; ok = []
    for t in tp:
        i = int(t * sr) - n // 2
        if i < 0 or i + n > len(y): X.append(np.zeros(len(fr))); ok.append(False); continue
        X.append(np.abs(np.fft.rfft(y[i:i + n] * w)) ** 2); ok.append(True)
    X = np.array(X); ok = np.array(ok); E = 10 * np.log10(X[:, (fr >= 100) & (fr < 8000)].sum(1) + 1e-20); v = (f0 > 0) & ok
    cls = np.array([''] * len(tp), dtype=object); gmax = E[ok].max()
    lm = np.array([E[max(0, i - 15):i + 16].max() for i in range(len(E))])
    flux = np.r_[0, np.mean(np.abs(np.diff(10 * np.log10(X[:, (fr > 200) & (fr < 5000)] + 1e-20), axis=0)), 1)]
    for i in range(len(tp)):
        if not ok[i] or E[i] < gmax - 40: continue
        if v[i]:
            pre = v[max(0, i - 4):i]; post = v[i + 1:i + 5]
            if E[i] > lm[i] - 8 and flux[i] < np.percentile(flux[v], 50): cls[i] = 'vowel_hold'
            elif E[i] < lm[i] - 10 and E[i] > lm[i] - 30: cls[i] = 'voiced_low'
            j = i
            while j > 0 and v[j - 1]: j -= 1
            if i - j < 6 and j >= 4 and not v[j - 4:j].any(): cls[i] = 'vowel_on'
            k = i
            while k < len(v) - 1 and v[k + 1]: k += 1
            if k - i < 6 and k + 4 < len(v) and not v[k + 1:k + 5].any(): cls[i] = 'vowel_off'
        else:
            if X[i, (fr >= 4000) & (fr < 8000)].sum() > 0.25 * X[i, (fr >= 100) & (fr < 8000)].sum(): cls[i] = 'noise'
    return X, fr, cls


def summarise(acc):
    out = {}
    for c in CL:
        if not acc.get(c): continue
        m = np.mean(acc[c], 0); fr = acc['_fr']; tot = m[(fr >= 100) & (fr < 8000)].sum()
        b = {k: float(10 * np.log10(m[(fr >= lo) & (fr < hi)].sum() / tot)) for k, (lo, hi) in BANDS.items()}
        oc = [(f, 10 * np.log10(m[(fr >= f / np.sqrt(2)) & (fr < f * np.sqrt(2))].sum() + 1e-20)) for f in (500, 1000, 2000, 4000, 8000)]
        b['tilt'] = float(np.polyfit(np.log2([o[0] for o in oc]), [o[1] for o in oc], 1)[0]); b['n'] = len(acc[c]); out[c] = b
    return out


def add(acc, y, sr):
    X, fr, cls = frames(y, sr); acc['_fr'] = fr
    for c in CL:
        sel = X[cls == c]
        if len(sel): acc.setdefault(c, []).extend(list(sel / sel.sum(1, keepdims=True)))


if __name__ == '__main__':
    res = {}
    if sys.argv[1] == 'real':
        A = '/home/claude/data/lmssd/LM-SSD/audio/'
        for name, pat in (('woman_4F', A + '*_CM_C0_4F_*.wav'), ('man_1M', A + '*_CM_C0_1M_*.wav'), ('man_2M', A + '*_CM_C0_2M_*.wav'), ('man_album', '/home/claude/data/albumdb/stems_raw/*/vox_lead.wav')):
            acc = {}
            for f in sorted(glob.glob(pat))[:8]:
                sr, y = wavfile.read(f); add(acc, y, sr)
            res[name] = summarise(acc); print(name, {c: (round(b['ring'], 1), round(b['air'], 1), round(b['weight'], 1), b['n']) for c, b in res[name].items()}, flush=True)
        json.dump(res, open(os.path.join(HERE, 'situ_real.json'), 'w'), indent=1)
    else:
        PROTO = os.path.join(HERE, '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO); os.chdir(PROTO)
        import line_probe as LP, asr_suite as AS
        R = json.load(open(os.path.join(HERE, 'real.json')))
        lines = [(n, *(AS.SUITE.get(n) or AS._S2[n])) for n in ['n%d' % i for i in range(8)] + ['m%d' % i for i in range(8)]]
        for who, body, ref in (('man', 'male', 192.0), ('woman', 'female', R['lmssd_4F']['f0_median'])):
            os.environ['V2_BODY'] = body
            import importlib, cfg, v2, score
            for m_ in (v2, score, LP): importlib.reload(m_)
            acc = {}
            for n, T_, N_ in lines:
                med = np.median([m for m, d in N_]); sh = round(12 * np.log2(ref / 440.0) + 69 - med)
                y, fs, art = LP.render_ours(T_, [(m + sh, d) for m, d in N_]); add(acc, np.nan_to_num(np.asarray(y, float)), fs)
            res[who] = summarise(acc); print(who, {c: (round(b['ring'], 1), round(b['air'], 1), round(b['weight'], 1), b['n']) for c, b in res[who].items()}, flush=True)
        json.dump(res, open(os.path.join(HERE, 'situ_ours.json'), 'w'), indent=1)
