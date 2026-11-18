"""D23: our vowel targets against real sung English vowels (men): every vowel token in NUS sung (the 12 NUS men) and
GTSinger's tenor (all groups), F1 / F2 / F3 at 50 % (Praat), median per vowel; spoken (NUS read, LibriSpeech men) for
reference. Ours: the targets' F (g_vowels male cardinals + g_vowels_more), as score maps each ARPAbet vowel.
    python3 d23_vowels.py"""
import os, sys, json, collections
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import refs, score as SC
V = ['aa', 'ae', 'ah', 'ao', 'eh', 'er', 'ih', 'iy', 'uh', 'uw', 'aw', 'ay', 'ey', 'ow', 'oy']
def tokens(mode, srcs, per=150):
    I = json.load(open(refs.INDEX)); bag = collections.defaultdict(list)
    for w, L in I.items():
        for t in L:
            if t['sex'] != 'M' or t['mode'] != mode or t['src'] not in srcs: continue
            for a, b, p in t['phones']:
                if p in V and b - a >= 0.06 and len(bag[p]) < per: bag[p].append((t, a, b))
    return bag
def measure(bag):
    out = {}
    cache = {}
    for v, L in bag.items():
        R = []
        for t, a, b in L:
            try:
                key = t['loc'] if t['src'] != 'libri' else None
                tt = dict(t); tt['a'], tt['b'] = a, b
                x, sr, t0 = refs.load(tt, pad=0.03)
                F = parselmouth.Sound(x, sr).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
                m = 0.5 * (a + b) - t0; R.append([F.get_value_at_time(k, m) for k in (1, 2, 3)])
            except Exception: pass
        if R: out[v] = dict(n=len(R), F=np.round(np.nanmedian(np.array(R), 0)).tolist())
    return out
if __name__ == '__main__':
    sung = measure(tokens('sung', ('nus', 'gts')))
    spoken = measure(tokens('spoken', ('nus', 'libri'), per=120))
    ours = {}
    for v in V:
        k = SC.VOWEL.get(v.upper()) or (SC.DIPH.get(v.upper(), (None,))[0])
        if k in SC.M if hasattr(SC, 'M') else False: pass
    json.dump(dict(sung=sung, spoken=spoken), open(os.path.join(HERE, '..', 'research', 'runs', 'd23', 'vowels_real.json'), 'w'), indent=1)
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    M = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels_more.json')))
    def ourF(v):
        k = SC.VOWEL.get(v.upper()); d = SC.DIPH.get(v.upper())
        k = d[0] if d else k
        src = {'aa': 'a', 'iy': 'i', 'uw': 'u', 'eh': 'e', 'ow0': 'o'}.get(k, k)
        r = G.get(src) or M.get(k)
        return k, (np.round(r['F'][:3]).astype(int).tolist() if r else None)
    print('%-3s %-5s %-18s %-22s %-22s' % ('v', 'ours', 'our target F1/F2/F3', 'sung men (n)', 'spoken men (n)'))
    for v in V:
        k, F = ourF(v); s = sung.get(v); p = spoken.get(v)
        print('%-3s %-5s %-18s %-22s %-22s' % (v, k, F, ('%s (%d)' % (s['F'], s['n'])) if s else '-', ('%s (%d)' % (p['F'], p['n'])) if p else '-'), flush=True)
