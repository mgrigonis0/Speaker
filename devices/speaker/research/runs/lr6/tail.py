"""lr6: the recording room's tail in VocalSet Row: the level in 10 ms steps after the line's last sound ends (the
first 10 ms frame 25 dB under the last note's loudest), dB re that loudest; a room shows a steady decay, a dry booth a
drop to the noise floor."""
import glob, pickle, numpy as np
for sex in ('female', 'male'):
    rows = []
    for f in sorted(glob.glob('/home/claude/data/lr/%s[0-9].pkl' % sex)):
        d = pickle.load(open(f, 'rb')); y = d['y']; fs = 24000; n = 240
        e = 10 * np.log10(np.array([np.mean(y[i:i + n] ** 2) for i in range(0, len(y) - n, n)]) + 1e-20)
        top = e[-100:].max() if len(e) > 100 else e.max(); k = len(e) - 100 + int(np.argmax(e[-100:]))
        j = k + int(np.argmax(e[k:] < top - 25)) if (e[k:] < top - 25).any() else None
        if j is None or j + 8 > len(e): continue
        rows.append(e[j:j + 8] - top)
    r = np.median(np.array(rows), 0)
    print(sex, len(rows), 'singers; level re the last note after its sound ends, 0..70 ms:', ' '.join('%5.1f' % v for v in r))
