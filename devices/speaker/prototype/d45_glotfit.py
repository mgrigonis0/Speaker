"""d45: the glottis around voiceless consonants, sung: VOT of p / t / k before a vowel (from the signal, d44_vot.py) and
the voicing / level of a sonorant after a voiceless consonant (sw, tw, kw, pl, tr, sl, fl), on short sung items (G3,
two notes of 0.5 s), under the environment. Targets (NUS men sung, signal VOT): t 37, k 44, p 26 ms; sonorants after a
voiceless consonant voiced 1.00 at -0.6..-2.3 dB re the vowel (NUS + GTSinger men, runs/d44).
    python3 d45_glotfit.py TAG 'ENV=.. ENV=..'"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ.setdefault('SUITE_SET', '3')
HITEMS = [('a[AA1] ha[HH AA1]', 'h'), ('oh[OW1] hoe[HH OW1]', 'h'), ('home[HH OW1 M] home[HH OW1 M]', 'h'), ('road[R OW1 D] home[HH OW1 M]', 'h'),
          ('ee[IY1] he[HH IY1]', 'h')]
ITEMS = [('a[AA1] ta[T AA1]', 'stop'), ('a[AA1] ka[K AA1]', 'stop'), ('a[AA1] pa[P AA1]', 'stop'), ('ee[IY1] tee[T IY1]', 'stop'),
         ('a[AA1] sweet[S W IY1 T]', 'son'), ('a[AA1] twin[T W IH1 N]', 'son'), ('a[AA1] queen[K W IY1 N]', 'son'),
         ('a[AA1] play[P L EY1]', 'son'), ('a[AA1] tree[T R IY1]', 'son'), ('a[AA1] sleep[S L IY1 P]', 'son'), ('a[AA1] fly[F L AY1]', 'son')]

if __name__ == '__main__':
    tag = sys.argv[1]
    for kv in (sys.argv[2].split() if len(sys.argv) > 2 else []): k, v = kv.split('='); os.environ[k] = v
    import line_probe as LP, score as SC, lyrics as LY, d44_corpus as C, d44_tokens as TK, d44_vot as VT
    out = {'vot': {}, 'son': {}}
    out['h'] = {}
    for txt, kind in (HITEMS if os.environ.get('HONLY') else ITEMS + HITEMS):
        N = [(50, 0.5), (50, 0.5)]
        y, fs, art = LP.render_ours(txt, N); y = np.nan_to_num(np.asarray(y, float))
        notes, vt, ev, Tend = SC.timeline(LY.parse(txt, N)); ph = C.plan_phones(vt, ev, Tend)
        u = dict(id=txt, corpus='ours', singer=tag, sex='M', mode='sung', load=lambda y=y, fs=fs: (y, fs), phones=ph, notes=None)
        if kind == 'h':
            for r in TK.measure(u):
                if r['ph'] == 'hh' and r['prev'] != 'sil': out['h'][txt] = (r['voiced'], r['lev_rel'])
        elif kind == 'stop':
            # our release is known exactly: the plan's stop end; voicing onset = first run of 4 voiced 5 ms frames
            import parselmouth
            st = [e for e in ev if e[0] == 'stop'][0]; rel = st[3]
            pt = parselmouth.Sound(y / (np.abs(y).max() + 1e-9), fs).to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=900)
            ts = np.array(pt.xs()); vf = pt.selected_array['frequency'] > 0; on = np.nan
            for j in np.where((ts > rel) & vf)[0]:
                if j + 3 < len(vf) and vf[j:j + 4].all(): on = ts[j]; break
            out['vot'][txt] = on - rel
        else:
            for r in TK.measure(u):
                if r['cls'] in ('liquid', 'glide') and r['prev_cls'] in ('stop', 'fric'):
                    out['son'][txt] = (r['voiced'], r['lev_rel'])
    v = [x for x in out['vot'].values() if x == x]; s = list(out['son'].values())
    if s: print(tag, 'VOT ms', {k.split()[1][:2]: round(1000 * x, 1) for k, x in out['vot'].items() if x == x},
          '| sonorant voiced %.2f level %.1f' % (np.mean([a for a, b in s]), np.median([b for a, b in s])),
          {k.split()[1].split('[')[0]: (round(a, 2), round(b, 1)) for k, (a, b) in out['son'].items()}, flush=True)
    hv = list(out['h'].values())
    if hv: print(tag, 'h voiced %.2f level %.1f' % (np.mean([a for a, b in hv]), np.median([b for a, b in hv])), {k: (round(a, 2), round(b, 1)) for k, (a, b) in out['h'].items()}, flush=True)
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd45'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd45', 'glot_%s.json' % tag), 'w'), indent=1)
