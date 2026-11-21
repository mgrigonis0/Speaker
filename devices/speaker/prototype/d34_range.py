"""d34: capability map — both bodies across their ranges. Per body and pitch: a held "ma" (1.2 s): F0 accuracy (cents,
median over the vowel's middle 60 %), voiced share of that span, HNR (Praat cc), non-finite / silent; and "Hold me close
and never let me go" (asr_suite n3's melody) transposed so its median note is that pitch: ASR word accuracy.
python3 d34_range.py male|female [midi,...]  -> renders/d34/<body>_<midi>_{ma,line}.wav, research/runs/d34/range_<body>.json"""
import os, sys, json
import numpy as np, parselmouth
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
body = sys.argv[1]; os.environ['V2_BODY'] = body
import line_probe as LP, asr_suite as A, asr
P = {'male': [36, 41, 45, 50, 55, 60, 64, 67, 69], 'female': [50, 55, 60, 64, 67, 69, 72, 76, 79, 81]}[body]
if len(sys.argv) > 2: P = [int(v) for v in sys.argv[2].split(',')]
OUT = os.path.join(HERE, '..', 'renders', 'd34'); os.makedirs(OUT, exist_ok=True)
T, N = A.SUITE['n3']; med = float(np.median([m for m, d in N]))
res = {}
for p in P:
    r = {}
    try:
        y, fs, art = LP.render_ours('ma', [(p, 1.2)]); x = np.asarray(y, float); fs = int(fs)
        r['finite'] = bool(np.isfinite(x).all()); x = np.nan_to_num(x)
        wavfile.write(os.path.join(OUT, '%s_%d_ma.wav' % (body, p)), fs, (x / (np.abs(x).max() + 1e-9) * 0.89 * 32767).astype(np.int16))
        m = [e for e in art['events'] if e[1].lower() == 'm'][0]; a = m[3] + 0.2 * (1.2 - (m[3] - 0)); a = m[3] + 0.15; b = a + 0.6
        S = parselmouth.Sound(x[int(a * fs):int(b * fs)], fs); f0t = 440 * 2 ** ((p - 69) / 12)
        Pt = S.to_pitch(time_step=0.005, pitch_floor=max(40, f0t / 2.5), pitch_ceiling=min(1500, f0t * 2.5))
        f = Pt.selected_array['frequency']; v = f[f > 0]
        r['voiced'] = round(float(len(v) / max(len(f), 1)), 2)
        r['cents'] = round(float(1200 * np.log2(np.median(v) / f0t)), 0) if len(v) else None
        r['hnr'] = round(float(parselmouth.praat.call(S.to_harmonicity_cc(minimum_pitch=max(40, f0t / 2)), 'Get mean', 0, 0)), 1)
        r['rms_db'] = round(float(20 * np.log10(np.sqrt(np.mean(x[int(a * fs):int(b * fs)] ** 2)) + 1e-12)), 1)
    except Exception as e: r['err_ma'] = str(e)[:80]
    try:
        NN = [(m + (p - med), d) for m, d in N]
        y, fs, art = LP.render_ours(T, NN); x = np.nan_to_num(np.asarray(y, float)); fn = os.path.join(OUT, '%s_%d_line.wav' % (body, p))
        wavfile.write(fn, int(fs), (x / (np.abs(x).max() + 1e-9) * 0.89 * 32767).astype(np.int16))
        hyp = asr.transcribe(fn); r['asr'] = round(asr.accuracy(T, hyp), 2); r['hyp'] = hyp
    except Exception as e: r['err_line'] = str(e)[:80]
    res[p] = r; print(body, p, r, flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd34', 'range_%s.json' % body), 'w'), indent=1)
