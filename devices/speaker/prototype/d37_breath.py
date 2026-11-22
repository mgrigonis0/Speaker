"""d37: singers' breaths between phrases (NUS sung songs: pauses 'sil' / 'sp' of 0.25-1.5 s inside a song). Per pause: the
loudest 100 ms (rms, dB) re the song's median vowel level, its 1-6 kHz share and spectral centroid (0.3-8 kHz), and how
many pauses carry an audible breath (loudest 100 ms within 45 dB of the vowels and centroid > 1 kHz: noise, not hum).
    python3 d37_breath.py [M|F]"""
import os, sys, glob, json
import numpy as np, soundfile as sf
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
sexmap = {}
idx = json.load(open('/home/claude/data/refs_index.json'))
for lst in idx.values():
    for t in lst:
        if t['src'] == 'nus': sexmap[t['speaker']] = t['sex']
sex = sys.argv[1] if len(sys.argv) > 1 else 'M'
R = []
for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
    spk = os.path.basename(lab).split('_')[0]
    if sexmap.get(spk) != sex: continue
    wav = os.path.join('/home/claude/data/nus_wav', os.path.basename(lab).replace('.txt', '.wav'))
    if not os.path.exists(wav): continue
    x, sr = sf.read(wav); x = x if x.ndim == 1 else x.mean(1)
    L = [l.split() for l in open(lab) if len(l.split()) == 3]
    L = [(float(a), float(b), p) for a, b, p in L]
    vl = [10 * np.log10(np.mean(x[int(a * sr):int(b * sr)] ** 2) + 1e-20) for a, b, p in L if p in VOW and b - a > 0.15]
    if not vl: continue
    vm = np.median(vl)
    for i, (a, b, p) in enumerate(L):
        if p in ('sil', 'sp') and 0.25 <= b - a <= 1.5 and 0 < i < len(L) - 1:
            s = x[int(a * sr):int(b * sr)]; w = int(0.1 * sr)
            best, bi = -1e9, 0
            for j in range(0, len(s) - w, int(0.02 * sr)):
                e = 10 * np.log10(np.mean(s[j:j + w] ** 2) + 1e-20)
                if e > best: best, bi = e, j
            seg = s[bi:bi + w] * np.hanning(w); F = np.abs(np.fft.rfft(seg)) ** 2; f = np.fft.rfftfreq(w, 1 / sr)
            b_ = (f >= 300) & (f <= 8000); cen = (F[b_] * f[b_]).sum() / (F[b_].sum() + 1e-20)
            R.append((best - vm, cen, b - a, bi / sr / (b - a)))
R = np.array(R); aud = (R[:, 0] > -45) & (R[:, 1] > 1000)
print('NUS %s pauses %d: audible breath in %.2f; its loudest 100 ms %+.1f dB re vowels (IQR %+.0f..%+.0f), centroid %.0f Hz '
      '(IQR %.0f-%.0f), pause %.2f s, peak at %.2f of the pause' % (sex, len(R), aud.mean(), np.median(R[aud, 0]), *np.percentile(R[aud, 0], [25, 75]),
      np.median(R[aud, 1]), *np.percentile(R[aud, 1], [25, 75]), np.median(R[aud, 2]), np.median(R[aud, 3])))
