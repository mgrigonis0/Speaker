"""d102: how real voices sound, not their pitch (the user 20:40): the long-term spectrum of voiced singing and its band
balance: weight (100-500 Hz), body (500-1500), presence (1.5-2.5 k), ring (2.5-4 k), air (4-8 k), each in dB re the
voiced total, plus the tilt (dB / octave, 0.5-8 kHz). Real: LM-SSD close mic (CC BY 4.0) woman 4F (3F excluded: "weird
phasing wobble"), men 1M, 2M; AlbumDB raw lead (man). Voiced frames only (Praat pitch present, level within 30 dB of the
loudest); every file weighted equally.
    python3 -I d102_ltas.py real          -> real.json
    python3 -I d102_ltas.py ours          -> ours.json (our man and woman, the suite lines + test lines, at the real singers' median pitch)"""
import os, sys, glob, json
import numpy as np, parselmouth
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
BANDS = {'weight': (100, 500), 'body': (500, 1500), 'presence': (1500, 2500), 'ring': (2500, 4000), 'air': (4000, 8000)}


def ltas(y, sr):
    y = np.asarray(y, float); y = y if y.ndim == 1 else y.mean(1); y = y / (np.abs(y).max() + 1e-12)
    s = parselmouth.Sound(y, float(sr)); p = s.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=1000)
    f0 = p.selected_array['frequency']; tp = p.xs(); n = 2048; h = int(0.01 * sr); w = np.hanning(n); P = []; L = []; F = []
    for t, f in zip(tp, f0):
        i = int(t * sr) - n // 2
        if f <= 0 or i < 0 or i + n > len(y): continue
        X = np.abs(np.fft.rfft(y[i:i + n] * w)) ** 2; P.append(X); L.append(10 * np.log10(X.sum() + 1e-20)); F.append(f)
    P = np.array(P); L = np.array(L); keep = L > L.max() - 30
    m = P[keep].mean(0); fr = np.fft.rfftfreq(n, 1 / sr); tot = m[(fr >= 100) & (fr < 8000)].sum()
    b = {k: float(10 * np.log10(m[(fr >= lo) & (fr < hi)].sum() / tot)) for k, (lo, hi) in BANDS.items()}
    oc = [(f, 10 * np.log10(m[(fr >= f / np.sqrt(2)) & (fr < f * np.sqrt(2))].sum() + 1e-20)) for f in (500, 1000, 2000, 4000, 8000)]
    b['tilt_db_oct'] = float(np.polyfit(np.log2([o[0] for o in oc]), [o[1] for o in oc], 1)[0])
    b['f0_median'] = float(np.median(np.array(F)[keep])); b['frames'] = int(keep.sum())
    third = [(float(fc), float(10 * np.log10(m[(fr >= fc / 2 ** (1 / 6)) & (fr < fc * 2 ** (1 / 6))].sum() / tot))) for fc in 2 ** np.arange(np.log2(100), np.log2(8000), 1 / 3)]
    b['third_oct'] = third
    return b


def agg(rs):
    k = [x for x in rs[0] if x not in ('third_oct',)]
    out = {x: float(np.mean([r[x] for r in rs])) for x in k}
    out['third_oct'] = [(rs[0]['third_oct'][i][0], float(np.mean([r['third_oct'][i][1] for r in rs]))) for i in range(len(rs[0]['third_oct']))]
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'real':
        A = '/home/claude/data/lmssd/LM-SSD/audio/'; res = {}
        for spk in ('4F', '1M', '2M'):
            rs = []
            for f in sorted(glob.glob(A + '*_CM_C0_%s_*.wav' % spk)):
                sr, y = wavfile.read(f); rs.append(ltas(y, sr))
            res['lmssd_' + spk] = agg(rs); print(spk, {k: round(v, 1) for k, v in res['lmssd_' + spk].items() if k != 'third_oct'}, flush=True)
        rs = []
        for f in sorted(glob.glob('/home/claude/data/albumdb/stems_raw/*/vox_lead.wav')):
            sr, y = wavfile.read(f); rs.append(ltas(y, sr))
        res['albumdb_M'] = agg(rs); print('albumdb', {k: round(v, 1) for k, v in res['albumdb_M'].items() if k != 'third_oct'})
        json.dump(res, open(os.path.join(HERE, 'real.json'), 'w'), indent=1)
    else:
        PROTO = os.path.join(HERE, '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO); os.chdir(PROTO)
        import line_probe as LP, asr_suite as AS
        R = json.load(open(os.path.join(HERE, 'real.json')))
        lines = [(n, *(AS.SUITE.get(n) or AS._S2[n])) for n in ['n%d' % i for i in range(8)] + ['m%d' % i for i in range(8)]]
        res = {}
        for who, body, ref in (('man', 'male', np.mean([R['lmssd_1M']['f0_median'], R['lmssd_2M']['f0_median']])), ('woman', 'female', R['lmssd_4F']['f0_median'])):
            os.environ['V2_BODY'] = body
            import importlib, cfg, v2, score
            for m_ in (v2, score, LP): importlib.reload(m_)
            rs = []
            for n, T_, N_ in lines:
                med = np.median([m for m, d in N_]); sh = round(12 * np.log2(ref / 440.0) + 69 - med)
                y, fs, art = LP.render_ours(T_, [(m + sh, d) for m, d in N_]); rs.append(ltas(np.nan_to_num(np.asarray(y, float)), fs))
            res[who] = agg(rs); print(who, {k: round(v, 1) for k, v in res[who].items() if k != 'third_oct'}, flush=True)
        json.dump(res, open(os.path.join(HERE, 'ours.json'), 'w'), indent=1)
