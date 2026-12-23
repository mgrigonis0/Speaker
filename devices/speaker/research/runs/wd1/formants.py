"""wd1: resonances (Praat, Burg) through each sound of Row, ours against real singers: median Hz at 20, 50 and 80 % of the sound.
python3 formants.py SEX RENDER.wav..   prints ours - real in semitone-like % and how many real sd that is"""
import sys, json, glob, numpy as np, parselmouth as pm, near as NR
sex = sys.argv[1]; MX = 5500 if sex == 'female' else 5000; ROW = 10
def tr(f, ph):
    F = pm.Sound(f).to_formant_burg(0.005, 5, MX, 0.025, 50.); O = []
    for p, w, a, b, _ in ph:
        O.append([[np.nanmedian([F.get_value_at_time(k, a + (b - a) * (c + d)) for d in (-.08, -.04, 0, .04, .08)]) for k in (1, 2, 3, 4)] for c in (.2, .5, .8)])
    return np.array(O)
R = []
for j in sorted(glob.glob(NR.D + 'd105/vs_%s*_straight.json' % sex)):
    d = json.load(open(j)); ph = [q for q in d['phrases'][0]['ph'] if q[1] < 9]; R.append(tr(d['take']['f'], ph))
R = np.array(R); names = [(p[0], p[1]) for p in ph]; m = np.nanmedian(R, 0); s = 1.48 * np.nanmedian(np.abs(R - m), 0) + .02 * m
for f in sys.argv[2:]:
    q = tr(f, NR.align(f)); print(f[-32:], ' sound: real F1 F2 F3 F4 mid | ours/real F1..F4 at start, middle, end (percent), * = beyond 2 real sd')
    for i, (p, w) in enumerate(names):
        if p in 'S T D B JH DH'.split(): continue
        print('%-3s%d  %s | ' % (p, w, ' '.join('%5.0f' % v for v in m[i, 1])) + '  |  '.join(' '.join('%+4.0f%s' % (100 * (q[i, c, k] / m[i, c, k] - 1), '*' if abs(q[i, c, k] - m[i, c, k]) > 2 * s[i, c, k] else ' ') for k in range(4)) for c in range(3)))
    v = [i for i, (p, _) in enumerate(names) if p in ('OW AO EH AW IY AH').split()]; print('median over vowels, middle: ' + ' '.join('F%d %+.0f%%' % (k + 1, 100 * (np.nanmedian(q[v, 1, k] / m[v, 1, k]) - 1)) for k in range(4)))
