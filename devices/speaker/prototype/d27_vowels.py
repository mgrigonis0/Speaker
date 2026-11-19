"""D27: the men's vowel formants measured where formants can be measured — voice F0 at most 180 Hz (our lines sit at
130-200 Hz; above that a Burg tracker locks onto harmonics and F1 reads high). Sung (NUS / GTSinger, men) and spoken
(LibriSpeech, men), vowels >= 90 ms, F1-F3 at 25 / 50 / 90 %. The d23 set (renders/g_vowels_eng.json) was measured from
sung tokens at every pitch.  python3 d27_vowels.py  -> runs/d27/vowels_lowf0.json"""
import os, sys, json, collections
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs
VS = ['aa', 'ae', 'ah', 'ao', 'eh', 'ih', 'iy', 'uh', 'uw', 'er', 'ey', 'ay', 'oy', 'ow', 'aw']
PER = int(os.environ.get('D27_PER', '70'))


def main():
    I = json.load(open(refs.INDEX)); bag = collections.defaultdict(list)
    rng = np.random.default_rng(5)
    words = list(I.keys()); rng.shuffle(words)
    for w in words:
        for t in I[w]:
            if t['sex'] != 'M': continue
            mode = 'sung' if t['src'] in ('nus', 'gts') else 'spoken'
            for a, b, p in t['phones']:
                if p in VS and b - a >= 0.09 and len(bag[(p, mode)]) < PER * (3 if mode == 'sung' else 1):
                    bag[(p, mode)].append((t, a, b))
    out = {}
    for (v, mode), L in sorted(bag.items()):
        R = []
        for t, a, b in L:
            tt = dict(t); tt['a'], tt['b'] = a, b
            try:
                x, sr, t0 = refs.load(tt, pad=0.03)
                if np.ndim(x) > 1: x = np.mean(x, 1)
                s = parselmouth.Sound(np.asarray(x, float), sr)
                f0 = s.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']
                f0 = np.median(f0[f0 > 0]) if (f0 > 0).any() else np.nan
                if not (f0 <= 180): continue
                F = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
                R.append([[F.get_value_at_time(k, a + q * (b - a) - t0) for k in (1, 2, 3)] for q in (0.25, 0.5, 0.9)] + [[f0, b - a, 0]])
            except Exception:
                pass
        if len(R) >= 8:
            m = np.nanmedian(np.array(R, float), 0)
            out['%s|%s' % (v, mode)] = dict(n=len(R), F25=np.round(m[0]).tolist(), F50=np.round(m[1]).tolist(), F90=np.round(m[2]).tolist(), f0=round(m[3][0]))
            print(v, mode, out['%s|%s' % (v, mode)], flush=True)
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd27', 'vowels_lowf0.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
