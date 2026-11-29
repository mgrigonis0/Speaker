"""d55: the noise layer the user hears under every render (2026-11-29 15:16: "the underlying layer of noise, why is it there,
in all cases all the time"). Measures, on voiced frames (periodic, loud) and on quiet frames (rests):
  HNR (Boersma's autocorrelation HNR, 0-4 kHz), band levels re the 0-4 kHz level (4-8, 8-12, 12-16, 16-20 kHz),
  the level between the harmonics (0-4 kHz: the spectrum's floor between the partials re the partials' peaks),
  quiet frames' level re the file's loudest frames.
for ours (renders/asr/TAG) vs the GTSinger tenor's own recordings, and on probes rendered with each noise source off.
    python3 d55_noise.py files              -> ours (D53K) vs the singer
    python3 d55_noise.py probe              -> held vowel + moon line, each source off in turn"""
import os, sys, glob, json, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd55'); os.makedirs(OUT, exist_ok=True)
SR = 44100


def load(fn):
    sr, x = wavfile.read(fn); x = np.asarray(x, float)
    if x.ndim > 1: x = x.mean(1)
    if sr != SR: x = resample_poly(x, SR, sr)
    return x / (np.abs(x).max() + 1e-9)


def frames(x, n=2048, hop=512):
    for i in range(0, len(x) - n, hop): yield x[i:i + n]


def hnr(f):
    """Boersma 1993: normalized autocorrelation peak r in 2.5-12.5 ms (80-400 Hz), window-corrected; HNR = 10 log r/(1-r)"""
    w = np.hanning(len(f)); fw = (f - f.mean()) * w
    def ac(s):
        S = np.fft.rfft(s, 2 * len(s)); r = np.fft.irfft(np.abs(S) ** 2)[:len(s)]; return r / (r[0] + 1e-20)
    r = ac(fw) / (ac(w) + 1e-20)
    lo, hi = int(SR / 400), int(SR / 80)
    k = lo + np.argmax(r[lo:hi]); rr = min(r[k], 0.999999)
    return 10 * np.log10(rr / (1 - rr)) if rr > 0 else -20.0, SR / k


def stats(x):
    E = np.array([np.sum(f ** 2) for f in frames(x)]); top = np.percentile(E, 95) + 1e-20
    rows = []; quiet = []
    for f, e in zip(frames(x), E):
        if e < top * 1e-4: quiet.append(10 * np.log10(e / top + 1e-12)); continue
        if e < top * 0.1: continue
        h, f0 = hnr(f)
        if h < 5: continue                        # voiced only
        S = np.abs(np.fft.rfft(f * np.hanning(len(f)))) ** 2; fr = np.fft.rfftfreq(len(f), 1 / SR)
        b = lambda a, c: 10 * np.log10(S[(fr >= a) & (fr < c)].sum() + 1e-20)
        ref = b(50, 4000)
        # between-harmonic floor: per harmonic, the min within +-f0/2 vs the peak (0-4 kHz)
        fl = []
        for k in range(1, int(4000 / f0)):
            i = (fr > (k - 0.5) * f0) & (fr < (k + 0.5) * f0)
            if i.sum() > 3: fl.append(10 * np.log10(S[i].min() / S[i].max() + 1e-20))
        rows.append([h, b(4000, 8000) - ref, b(8000, 12000) - ref, b(12000, 16000) - ref, b(16000, 20000) - ref, np.median(fl) if fl else np.nan])
    return np.array(rows), np.array(quiet)


def summary(fns):
    R = []; Q = []
    for fn in fns:
        r, q = stats(load(fn))
        if len(r): R.append(r)
        Q.extend(q)
    R = np.vstack(R)
    return dict(n=len(R), hnr=float(np.median(R[:, 0])), b4_8=float(np.median(R[:, 1])), b8_12=float(np.median(R[:, 2])),
                b12_16=float(np.median(R[:, 3])), b16_20=float(np.median(R[:, 4])), floor=float(np.nanmedian(R[:, 5])),
                quiet=float(np.median(Q)) if Q else None, nquiet=len(Q))


def show(name, s):
    print('%-26s n %5d  HNR %5.1f dB  4-8k %6.1f  8-12k %6.1f  12-16k %6.1f  16-20k %6.1f  between-harm %6.1f  rests %s' % (
        name, s['n'], s['hnr'], s['b4_8'], s['b8_12'], s['b12_16'], s['b16_20'], s['floor'],
        '%.1f dB (%d)' % (s['quiet'], s['nquiet']) if s['quiet'] is not None else '-'), flush=True)


PROBE = r'''
import sys, numpy as np; sys.path.insert(0, '.')
import voice
from scipy.io import wavfile
text, notes, fn = sys.argv[1], eval(sys.argv[2]), sys.argv[3]
y, sr, art, M = voice.sing(text, notes)
y = np.nan_to_num(np.asarray(y, float)); y = y / (np.abs(y).max() + 1e-9) * 0.89
wavfile.write(fn, int(sr), (y * 32767).astype(np.int16))
'''
LINES = {'vowel': ('{ɑ}', [(48, 2.5)]),
         'moon': ('Give me the moon and the cold night', [(50, 0.347)] * 7 + [(50, 0.69)])}     # the suite's moon line
SETS = {'default': {}, 'no_glottal_noise': {'V2_GJET': '0', 'V2_ASP': '0'}, 'no_jet_noise': {'V2_JET': '0'},
        'no_noise_at_all': {'V2_GJET': '0', 'V2_ASP': '0', 'V2_JET': '0'}}
NN = {'V2_GJET': '0', 'V2_ASP': '0', 'V2_JET': '0'}
SETS2 = {'nonoise_no_flutter': dict(NN, V2_GEO_FL='0'), 'nonoise_no_jitter': dict(NN, V2_GEO_JIT='0'),
         'nonoise_no_vibrato': dict(NN, SPEAKER_VIB='0'), 'nonoise_steady': dict(NN, V2_GEO_FL='0', V2_GEO_JIT='0', SPEAKER_VIB='0'),
         'noise_steady': dict(V2_GEO_FL='0', V2_GEO_JIT='0', SPEAKER_VIB='0'),
         'laminar_gate_1200': dict(V2_GJGATE='1200'), 'laminar_gate_800': dict(V2_GJGATE='800')}

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'files':
        ours = sorted(glob.glob(os.path.join(HERE, '..', 'renders', 'asr', 'D53K', '*.wav')))
        gt = sorted(glob.glob('/home/claude/data/gtsinger/English/EN-Tenor-1/*/*/Control_Group/*.wav'))[::6][:40]
        S = {'ours D53K (22 lines)': summary(ours), 'GTSinger tenor (%d)' % len(gt): summary(gt)}
        for k, v in S.items(): show(k, v)
        json.dump(S, open(os.path.join(OUT, 'files.json'), 'w'), indent=1)
    elif cmd == 'probe':
        tmp = os.environ.get('D55_TMP', '/tmp'); S = {}
        sets = SETS2 if len(sys.argv) > 2 and sys.argv[2] == '2' else SETS
        for ln, (text, notes) in LINES.items():
            if sets is SETS2 and ln != 'vowel': continue
            for sn, env in sets.items():
                fn = os.path.join(tmp, 'd55_%s_%s.wav' % (ln, sn))
                if not os.path.exists(fn):
                    subprocess.run([sys.executable, '-c', PROBE, text, repr(notes), fn], env=dict(os.environ, **env), cwd=HERE, check=True,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                S[ln + ' ' + sn] = summary([fn]); show(ln + ' ' + sn, S[ln + ' ' + sn])
        json.dump(S, open(os.path.join(OUT, 'probe%s.json' % ('2' if sets is SETS2 else '')), 'w'), indent=1)
