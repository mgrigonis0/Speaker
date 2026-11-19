"""D27: final m vs n — the murmur's spectrum (middle 60 %, re the vowel's peak) and the vowel's last 40 ms F2 (the
transition into the closure). Men: spoken LibriSpeech tokens of the bench words (+ sung where any); ours: the bench renders
renders/d27/WORD_TAG.wav.  python3 d27_nasal.py TAG"""
import os, sys, json
import numpy as np, parselmouth, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs, d27_bench as DB
from scipy.io import wavfile
MW = ['home', 'time', 'dream', 'stream']; NW = ['moon', 'rain', 'sun', 'down', 'mine', 'wine']
def spec(x, sr, a, b, va, vb):
    def S(a, b):
        s = np.asarray(x[int(a * sr):int(b * sr)], float)
        if len(s) < 256: return None
        P = np.abs(np.fft.rfft(s * np.hanning(len(s)), 8192)) ** 2; f = np.fft.rfftfreq(8192, 1 / sr)
        return np.interp(np.arange(0, 4000, 20), f, 10 * np.log10(P + 1e-20))
    m = S(a + 0.2 * (b - a), b - 0.2 * (b - a)); v = S(va + 0.3 * (vb - va), vb - 0.3 * (vb - va))
    if m is None or v is None: return None, np.nan
    F = parselmouth.Sound(np.asarray(x, float), sr).to_formant_burg(time_step=0.003, max_number_of_formants=5, maximum_formant=5000)
    f2 = np.nanmedian([F.get_value_at_time(2, t) for t in np.arange(vb - 0.04, vb - 0.005, 0.005)])
    return m - v.max(), f2
tag = sys.argv[1]; res = {}
for grp, words in (('m', MW), ('n', NW)):
    men, our, f2m, f2o = [], [], [], []
    for w in words:
        for tok in refs.find(w, mode='spoken')[:15]:
            ph = tok['phones']
            if ph[-1][2] != grp or ph[-2][2] not in DB.VOW: continue
            x, sr, t0 = refs.load(tok, pad=0.1)
            s, f2 = spec(x, sr, ph[-1][0] - t0, ph[-1][1] - t0, ph[-2][0] - t0, ph[-2][1] - t0)
            if s is not None: men.append(s); f2m.append(f2)
        fn = os.path.join(HERE, '..', 'renders', 'd27', '%s_%s.wav' % (w, tag))
        if os.path.exists(fn):
            import score as SC, lyrics as LY, v2
            art = SC.build(LY.parse(w, DB.notes_for(w)), v2.CPS); ph, seq = DB.our_phones(w, art)
            sr, x = wavfile.read(fn); x = x.astype(float)
            s, f2 = spec(x, sr, ph[-1][0], ph[-1][1], ph[-2][0], ph[-2][1])
            if s is not None: our.append(s); f2o.append(f2)
    res[grp] = (np.median(men, 0), np.median(our, 0))
    print('%s: vowel-end F2 men %.0f (n %d) ours %.0f (n %d)' % (grp, np.nanmedian(f2m), len(f2m), np.nanmedian(f2o), len(f2o)))
f = np.arange(0, 4000, 20); plt.figure(figsize=(10, 4))
for grp, c in (('m', 'C0'), ('n', 'C3')):
    plt.plot(f, np.convolve(res[grp][0], np.ones(5) / 5, 'same'), c, lw=2, label='men ' + grp)
    plt.plot(f, np.convolve(res[grp][1], np.ones(5) / 5, 'same'), c + '--', label='ours ' + grp)
plt.legend(); plt.grid(alpha=.3); plt.ylim(-70, 0); plt.title('final nasal murmur re the vowel peak'); plt.xlabel('Hz')
plt.savefig(os.path.join(HERE, '..', 'research', 'runs', 'd27', 'nasal_%s.png' % tag), dpi=80)
