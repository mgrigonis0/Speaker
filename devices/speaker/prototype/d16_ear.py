"""D16 (2026-11-18): the ear's part in the consonant leaps. A typed line (notes as written), d13's fixes in force by the
caller; per-cycle F0 (v2's flow) re the note:
  leaps: cycles more than 2 st above the note within 80 ms of a consonant (count, and the highest)
  accuracy: median |cents| over the middle 60 % of each vowel (the ear's purpose: hit the note)
for the ear off / the ear as declared / + EAR_HUMAN / + EAR_HUMAN + EAR_MED.
    python3 d16_ear.py row"""
import os, sys, subprocess, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CASES = [('ear off', dict(SPEAKER_EAR_N='0')), ('ear (declared)', {}), ('ear human', dict(SPEAKER_EAR_HUMAN='1')),
         ('ear human + median 0.15 s', dict(SPEAKER_EAR_HUMAN='1', SPEAKER_EAR_MED='0.15')),
         ('ear + median 0.15 s', dict(SPEAKER_EAR_MED='0.15'))]
CHILD = r'''
import sys, json; sys.path.insert(0, %r)
import numpy as np, lines as LN, line_probe as LP, d14_line_f0 as L, d9_cycles as D, v2, score as SC
name = sys.argv[1]; text, notes = LN.LINES[name]
ug, f0, cmd, art, y = L.render(text, notes, ear=SC.EAR_N > 0)
t, f = D.cycles(ug); tgt = np.interp(t, np.arange(len(f0)) / v2.CPS, f0); st = 12 * np.log2(f / tgt)
sy, seg = LP.plan_segments(text, notes)
V = ('aa','ow','aw','eh','iy','ah','ay','uw','ao','ih','ey','er','ae','uh','oy')
cons = [(a, b) for k, p, a, b, *_ in art['events']]
near = np.zeros(len(t), bool)
for a, b in cons: near |= (t > a - 0.08) & (t < b + 0.08)
lp = near & (st > 2.0)
acc = []
for a, b, p in seg:
    if p in V and b - a > 0.08:
        s = (t > a + 0.2 * (b - a)) & (t < b - 0.2 * (b - a))
        if s.any(): acc += list(np.abs(100 * st[s]))
np.save('/tmp/d16_%%s.npy' %% sys.argv[2], np.c_[t, st])
print(json.dumps(dict(leaps=int(lp.sum()), highest=round(float(st[near].max()), 1), acc=round(float(np.median(acc)), 1), acc90=round(float(np.percentile(acc, 90)), 1))))
''' % HERE
if __name__ == '__main__':
    name = sys.argv[1]; res = {}
    for i, (tag, env) in enumerate(CASES):
        e = dict(os.environ); e.update(env)
        o = subprocess.run([sys.executable, '-c', CHILD, name, str(i)], capture_output=True, text=True, env=e, cwd=HERE)
        r = json.loads(o.stdout.strip().splitlines()[-1]); res[tag] = r
        print('%-28s leaps (cycles > +2 st near consonants) %3d, highest %+.1f st | vowel accuracy median %.0f cents, p90 %.0f' %
              (tag, r['leaps'], r['highest'], r['acc'], r['acc90']), flush=True)
    d = os.path.join(HERE, '..', 'research', 'runs', 'd16'); os.makedirs(d, exist_ok=True)
    json.dump(res, open(os.path.join(d, 'ear_%s.json' % name), 'w'), indent=1)
