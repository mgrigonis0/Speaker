"""D21 (2026-11-18): "boat" against real sung ow, everything over the vowel at once (time-normalised 0-100 %):
F0 (st re its median), level (dB re its max), F1 F2 F3 (Praat), H1-H2 (dB; breathiness / pressed), the level in 2-4 kHz
re 0-1 kHz (tilt; the "ring"), and narrowband spectrograms. Ours: renders/d20 row_4a / 4b, the "boat" vowel; real: NUS men's
long sung ow after a consonant.
    python3 d21_boat.py"""
import os, sys, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import stft
REAL = [('JLEE_sing_15', 107.44, 108.52, 'JLEE "d-ow"'), ('JTAN_sing_15', 105.96, 106.86, 'JTAN "d-ow"'),
        ('JTAN_sing_20', 9.10, 10.03, 'JTAN "g-ow"'), ('JLEE_sing_11', 17.11, 17.75, 'JLEE "n-ow"'), ('KENN_sing_04', 9.0, 10.39, 'KENN "h-ow"')]
OURS = [('../renders/d20/row_4a_old_vowels.wav', 3.16, 3.80, 'ours 4a "boat"'), ('../renders/d20/row_4b_path_vowels.wav', 3.16, 3.80, 'ours 4b "boat"')]
Q = np.linspace(0.02, 0.98, 25)
def measure(path, a, b):
    s = parselmouth.Sound(path); sr = s.sampling_frequency
    P = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=500); F = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    x = s.values[0]; out = dict(f0=[], lev=[], F1=[], F2=[], F3=[], h12=[], tilt=[])
    for q in Q:
        t = a + q * (b - a); f0 = P.get_value_at_time(t)
        seg = x[int((t - 0.02) * sr):int((t + 0.02) * sr)] * np.hanning(int(0.04 * sr))[:len(x[int((t - 0.02) * sr):int((t + 0.02) * sr)])]
        Sp = np.abs(np.fft.rfft(seg, 8192)); fr = np.fft.rfftfreq(8192, 1 / sr); dB = 20 * np.log10(Sp + 1e-9)
        out['lev'].append(10 * np.log10(np.mean(seg ** 2) + 1e-12)); out['f0'].append(f0)
        for k in (1, 2, 3): out['F%d' % k].append(F.get_value_at_time(k, t))
        if np.isfinite(f0):
            h = lambda f: dB[(fr > 0.9 * f) & (fr < 1.1 * f)].max()
            out['h12'].append(h(f0) - h(2 * f0))
        else: out['h12'].append(np.nan)
        e = lambda lo, hi: 10 * np.log10((Sp[(fr >= lo) & (fr < hi)] ** 2).sum() + 1e-12)
        out['tilt'].append(e(2000, 4000) - e(0, 1000))
    o = {k: np.array(v, float) for k, v in out.items()}
    o['f0'] = 12 * np.log2(o['f0'] / np.nanmedian(o['f0'])); o['lev'] -= np.nanmax(o['lev'])
    return o
if __name__ == '__main__':
    R = [(lab, measure(os.path.join(HB.NUS_WAV, n + '.wav'), a, b)) for n, a, b, lab in REAL]
    O = [(lab, measure(p, a, b)) for p, a, b, lab in OURS]
    keys = ('f0', 'lev', 'F1', 'F2', 'F3', 'h12', 'tilt')
    print('%-16s' % '' + ''.join('%22s' % k for k in keys))
    for lab, m in R + O:
        print('%-16s' % lab[:16] + ''.join('%8.0f%7.0f%7.0f' % (np.nanmedian(m[k][:5]), np.nanmedian(m[k][10:15]), np.nanmedian(m[k][-5:])) if k[0] == 'F' else
                                          '%8.1f%7.1f%7.1f' % (np.nanmedian(m[k][:5]), np.nanmedian(m[k][10:15]), np.nanmedian(m[k][-5:])) for k in keys))
    print('(each: start / middle / end of the vowel; f0 st re median; lev dB re max; h12 dB; tilt = 2-4 kHz re 0-1 kHz dB)')
    print('within-vowel movement (sd over the middle 80 %%): ' + ' | '.join('%s f0 %.2f st lev %.1f dB F2 %.0f' % (lab[:12], np.nanstd(m['f0'][3:-3]), np.nanstd(m['lev'][3:-3]), np.nanstd(m['F2'][3:-3])) for lab, m in R + O))
    fig, ax = plt.subplots(2, 4, figsize=(20, 8))
    for j, (p, a, b, lab) in enumerate([(os.path.join(HB.NUS_WAV, n + '.wav'), a, b, l) for n, a, b, l in REAL[:3]] + [OURS[0]] +
                                       [(os.path.join(HB.NUS_WAV, n + '.wav'), a, b, l) for n, a, b, l in REAL[3:]] + [OURS[1]] + [OURS[1]][:0]):
        if j >= 8: break
        sr, x = HB.read_wav(p); y = x[int((a - 0.15) * sr):int((b + 0.1) * sr)]
        f, t, Z = stft(y, sr, nperseg=4096, noverlap=4096 - 256); D = 20 * np.log10(np.abs(Z) + 1e-9); D -= D.max()
        A_ = ax.flat[j]; A_.imshow(D[f < 4000], origin='lower', aspect='auto', extent=[0, len(y) / sr, 0, 4000], vmin=-70, vmax=0, cmap='magma'); A_.set_title(lab)
    plt.tight_layout(); os.makedirs('../research/runs/d21', exist_ok=True); plt.savefig('../research/runs/d21/boat_vs_real.png', dpi=60)
