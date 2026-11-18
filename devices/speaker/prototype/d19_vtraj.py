"""D19 (2026-11-18): vowel formant paths, real vs ours. Real: NUS men (sung) F1 / F2 at 10-90 % of the vowel, median over
tokens, for 'ah' after dh ("the"), 'aw' ("down"...), 'ow' ("boat"...); GTSinger tenor for "the" / "down". Ours: the
plan's true formants (frequency model on the plan's area function, port included) through the same vowels of the
typed lines. python3 d19_vtraj.py"""
import os, sys, glob, json
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import human_bench as HB, atlas as AT
Q = (0.1, 0.3, 0.5, 0.7, 0.9)
def track(snd, a, b):
    F = snd.extract_part(a - 0.03, b + 0.03).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    return [[F.get_value_at_time(k, 0.03 + q * (b - a)) for q in Q] for k in (1, 2)]
def men(prev, vowel, nxt=None):
    R = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
        name = os.path.basename(f)[:-4]
        if name.split('_')[0] not in AT.MEN: continue
        seg = HB.labels(name); snd = None
        for i in range(1, len(seg)):
            if seg[i][2] != vowel or seg[i][1] - seg[i][0] < 0.08: continue
            if prev and seg[i - 1][2] not in prev: continue
            if nxt and (i + 1 >= len(seg) or seg[i + 1][2] not in nxt): continue
            if snd is None: snd = parselmouth.Sound(os.path.join(HB.NUS_WAV, name + '.wav'))
            R.append(track(snd, seg[i][0], seg[i][1]))
    R = np.array(R); return len(R), np.round(np.nanmedian(R, 0))
def gts(word, vowel_prefix):
    I = json.load(open('/home/claude/data/gtsinger/index.json')); import gts as G; R = []
    for x in I.get(word, []):
        if x['singer'] != 'EN-Tenor-1': continue
        tg = G.textgrid(x['wav'][:-4] + '.TextGrid'); ph = [(a, b, p) for a, b, p in tg['phone'] if a >= x['a'] - 1e-4 and b <= x['b'] + 1e-4]
        v = [r for r in ph if r[2].upper().startswith(vowel_prefix)]
        if not v or v[0][1] - v[0][0] < 0.08: continue
        R.append(track(parselmouth.Sound(x['wav']), v[0][0], v[0][1]))
    R = np.array(R); return len(R), (np.round(np.nanmedian(R, 0)) if len(R) else None)
if __name__ == '__main__':
    out = {}
    for tag, args in (('the (dh+ah)', (('dh',), 'ah')), ('down (d+aw)', (('d',), 'aw')), ('aw any', (None, 'aw')),
                      ('boat-like (b+ow)', (('b',), 'ow')), ('ow any', (None, 'ow')), ('ow before t/d', (None, 'ow', ('t', 'd')))):
        n, r = men(*args); out['men ' + tag] = dict(n=n, F1=r[0].tolist(), F2=r[1].tolist())
        print('men %-18s n %3d  F1 %s  F2 %s' % (tag, n, r[0], r[1]), flush=True)
    for w, v in (('the', 'AH'), ('down', 'AW'), ('go', 'OW'), ('know', 'OW')):
        n, r = gts(w, v)
        if r is not None:
            out['gts ' + w] = dict(n=n, F1=r[0].tolist(), F2=r[1].tolist()); print('GTS tenor %-10s n %3d  F1 %s  F2 %s' % (w, n, r[0], r[1]), flush=True)
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd19'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd19', 'vtraj_real.json'), 'w'), indent=1)
