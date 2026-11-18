"""D21: the NUS men's vibrato on long sung vowels (>= 0.6 s): rate (the 3.5-9 Hz peak of the detrended F0, st), extent
(sd of the detrended F0 over the vowel's middle, st; peak-to-peak ~ 2.8 sd for a sine), and its onset (first 100 ms
window whose sd reaches half the vowel's). python3 d21_vib.py"""
import os, sys, glob, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT
R = []
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    name = os.path.basename(f)[:-4]
    if name.split('_')[0] not in AT.MEN: continue
    seg = [s for s in HB.labels(name) if s[2] in HB.VOWELS and s[1] - s[0] >= 0.6]
    if not seg: continue
    snd = parselmouth.Sound(os.path.join(HB.NUS_WAV, name + '.wav'))
    for a, b, p in seg:
        P = snd.extract_part(a, b).to_pitch_ac(time_step=0.005, pitch_floor=60, pitch_ceiling=500)
        f0 = P.selected_array['frequency']; ok = f0 > 0
        if ok.mean() < 0.9: continue
        st = 12 * np.log2(f0[ok] / np.median(f0[ok])); t = P.xs()[ok]
        st = st - np.polyval(np.polyfit(t, st, 2), t)
        m = (t > 0.1 * (b - a)) & (t < 0.9 * (b - a)); x = st[m]
        if len(x) < 60: continue
        S = np.abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)), 4096)); fr = np.fft.rfftfreq(4096, 0.005)
        band = (fr > 3.5) & (fr < 9); rate = fr[band][np.argmax(S[band])]
        sd = float(np.std(x)); w = int(0.1 / 0.005); on = np.nan
        for k in range(0, len(st) - w, 4):
            if np.std(st[k:k + w]) >= 0.5 * sd: on = t[k]; break
        R.append((rate, sd, on, b - a))
R = np.array(R)
print('n', len(R), '| rate median %.2f Hz (IQR %.2f-%.2f) | extent sd median %.2f st (IQR %.2f-%.2f) | onset median %.2f s' %
      (np.median(R[:, 0]), *np.percentile(R[:, 0], [25, 75]), np.median(R[:, 1]), *np.percentile(R[:, 1], [25, 75]), np.nanmedian(R[:, 2])))
os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd21'), exist_ok=True)
json.dump(dict(n=len(R), rate=float(np.median(R[:, 0])), sd=float(np.median(R[:, 1])), onset=float(np.nanmedian(R[:, 2]))),
          open(os.path.join(HERE, '..', 'research', 'runs', 'd21', 'vibrato_men.json'), 'w'), indent=1)
