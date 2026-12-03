"""d74: VocalSet men's vowels across pitch (CC BY 4.0: Wilkins, Seetharaman, Wahl & Pardo 2018, Zenodo 1442513).

Per take (scales, arpeggios, long tones; techniques straight, vibrato, slow_forte, slow_piano) and per semitone the
singer holds: the median F1, F2, F3 over the steady frames. The same measurement is run on our renders
(d74_measure.measure), so both sides are in the same units, biases included:
  pitch   Praat AC (parselmouth, research only, never shipped), 70-600 Hz, 5 ms steps
  formants Burg LPC, 5 formants below 5000 Hz, 25 ms window, 5 ms steps
  a frame counts if voiced, within 0.35 semitone of its semitone, within 12 dB of the take's loudest 50 ms, and the
  pitch moves < 0.15 semitone in 10 ms (a held note, not a slide); a semitone counts with >= 8 such frames (40 ms).
    python3 -I d74_vocalset.py DATA_DIR  -> d74_vocalset.json  {singer: {technique: {vowel: {midi: [F1, F2, F3, n]}}}}
"""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d74_measure as MS

KINDS = ('scales', 'arpeggios', 'long_tones'); TECH = ('straight', 'vibrato', 'slow_forte', 'slow_piano')

if __name__ == '__main__':
    root = os.path.join(sys.argv[1], 'data_by_singer'); out = {}
    from scipy.io import wavfile
    for s in sorted(os.listdir(root)):
        if not s.startswith('male'): continue
        for k in KINDS:
            for t in TECH:
                d = os.path.join(root, s, k, t)
                if not os.path.isdir(d): continue
                for f in sorted(os.listdir(d)):
                    m = re.search(r'_([aeiou])\.wav$', f)
                    if not m: continue
                    sr, x = wavfile.read(os.path.join(d, f))
                    x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
                    for midi, F in MS.measure(x, sr).items():
                        cell = out.setdefault(s, {}).setdefault(t, {}).setdefault(m.group(1), {}).setdefault(str(midi), [])
                        cell.append(F)
                print(s, k, t, flush=True)
    # several takes may hold the same semitone: frame-weighted median of their medians
    for s in out:
        for t in out[s]:
            for v in out[s][t]:
                for mi, L in out[s][t][v].items():
                    L = np.array(L); w = L[:, 3]
                    med = [float(np.round(np.median(np.repeat(L[:, j], np.maximum(1, (w / 8).astype(int)))), 1)) for j in range(3)]
                    out[s][t][v][mi] = med + [int(w.sum())]
    json.dump(out, open(os.path.join(HERE, 'd74_vocalset.json'), 'w'), indent=0)
