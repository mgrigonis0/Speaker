"""D15 (2026-11-18): what happens between the consonants of "boat gently down the stream" (ours) vs real sung words.
Narrow- and wideband spectrograms, the plan's narrowest oral area, and voicing per 5 ms (Praat).
    python3 d15_cluster.py"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, lyrics as LY, lines as LN, score as SC, v2
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import stft
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd15'); os.makedirs(OUT, exist_ok=True)


def spec(ax, x, sr, t0, nper, fmax, title):
    f, t, Z = stft(x, sr, nperseg=nper, noverlap=nper - nper // 16); D = 20 * np.log10(np.abs(Z) + 1e-9); D -= D.max()
    ax.imshow(D[f < fmax], origin='lower', aspect='auto', extent=[t0, t0 + len(x) / sr, 0, fmax], vmin=-70, vmax=0, cmap='magma')
    ax.set_title(title, fontsize=9)


def voiced(x, sr, t0):
    s = parselmouth.Sound(x, sr); P = s.to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=600)
    ts = P.xs(); f = np.array([P.get_value_at_time(u) for u in ts]); return ts + t0, f


if __name__ == '__main__':
    sr, y = HB.read_wav(os.path.join(HERE, '..', 'renders', 'd14', 'row_1_fixed_steps.wav'))
    sy = LY.parse(*LN.LINES['row']); art = SC.build(sy, v2.CPS)
    A = np.array(art['aopen']); tt = np.arange(len(A)) / v2.CPS; amin = A[:, int(0.3 * A.shape[1]):].min(1)
    a, b = 3.0, 5.65
    x = y[int(a * sr):int(b * sr)]
    real = [('KENN_sing_17', 130.9, 131.6, '"down" (KENN)'), ('SAMF_sing_18', 19.55, 20.7, '"down" (SAMF)'),
            ('JLEE_sing_15', 18.3, 18.9, '"...ent..." (JLEE)'), ('ZHIY_sing_06', 60.45, 61.1, '"b-ow" (ZHIY)')]
    fig = plt.figure(figsize=(18, 14)); gs = fig.add_gridspec(4, 4)
    ax0 = fig.add_subplot(gs[0, :]); spec(ax0, x, sr, a, 2048, 1500, 'OURS "boat gently down the" narrowband 0-1.5 kHz (harmonics)')
    ax1 = fig.add_subplot(gs[1, :], sharex=ax0); spec(ax1, x, sr, a, 256, 5000, 'OURS wideband 0-5 kHz (formants)')
    ax2 = fig.add_subplot(gs[2, :], sharex=ax0)
    s = (tt > a) & (tt < b); ax2.semilogy(tt[s], amin[s], 'C0', label='narrowest oral area (cm²), plan')
    tv, fv = voiced(x, sr, a); ax2b = ax2.twinx(); ax2b.plot(tv, fv, 'C3.', ms=3, label='F0 (Praat)'); ax2b.set_ylabel('F0 Hz')
    for k, p, a_, b_, *_ in art['events']:
        if a <= a_ <= b: ax2.axvspan(a_, max(b_, a_ + 0.004), color='0.85'); ax2.text(a_, 3, p, fontsize=9)
    ax2.set_ylim(1e-3, 10); ax2.legend(loc='lower left'); ax2.set_title('the plan between the consonants: grey = consonant holds', fontsize=9)
    for j, (nm, ra, rb, lab) in enumerate(real):
        srr, xr = HB.read_wav(os.path.join(HB.NUS_WAV, nm + '.wav')); xr = xr[int(ra * srr):int(rb * srr)]
        axr = fig.add_subplot(gs[3, j]); spec(axr, xr, srr, ra, 2048, 1500, 'REAL ' + lab + ' narrowband')
    plt.tight_layout(); plt.savefig(os.path.join(OUT, 'boat_gently_down.png'), dpi=70)
    # the micro-vowels: gaps between consecutive consonant holds where the plan's tract reopens past 0.3 cm2
    ev = sorted([(a_, b_, p) for k, p, a_, b_, *_ in art['events']])
    print('gaps between consonants of one cluster (next consonant starts < 120 ms after), tract opening in the gap:')
    for (a1, b1, p1), (a2, b2, p2) in zip(ev[:-1], ev[1:]):
        if 0 < a2 - b1 < 0.12:
            g = (tt > b1) & (tt < a2)
            print('  %s -> %s  gap %3.0f ms  widest oral narrowing in it %.2f cm2' % (p1, p2, 1000 * (a2 - b1), amin[g].max() if g.any() else -1))
