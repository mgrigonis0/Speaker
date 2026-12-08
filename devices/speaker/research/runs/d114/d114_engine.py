"""d114 stage D, the engine in the loop: render the held vowels with today's postures and with the fitted ones (the full
engine), measure the partial bands at the vowel's start (0.3-0.7 s: the diphthongs' first target), and compare with the
real singers and with the fast model's promise.
    V2_BODY=male python3 -I d114_engine.py fit_male.json [TAG]  -> engine_<body><TAG>.json, printed table
The man's fitted postures go in through SPEAKER_SINGX (his vowels, applied last); hers through SPEAKER_FEMV84 (a copy of
today's file with the fitted keys replaced)."""
import os, sys, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
BODY = os.environ.get('V2_BODY', 'male')
WORD = {'ii': 'see', 'ah': 'but', 'ow0n': 'so', 'aw0': 'down', 'ay0': 'life'}
CHILD = r'''
import os, sys, json
sys.path.insert(0, %(proto)r); sys.path.insert(0, %(here)r); os.chdir(%(proto)r)
import numpy as np, cfg, voice, score as SC, v2, pitch_ac
import d114_fast as FA
cap = {}
_e = SC.ear
def ec(*a, **k):
    r = _e(*a, **k); cap['o'] = r[0]; return r
SC.ear = ec
res = {}
for key, word, midi in %(jobs)r:
    y, sr, art, M = voice.sing(word, [(midi, 1.6)])
    y = np.asarray(cap['o'][0], float); ys = y[int(0.3 * sr):int(0.7 * sr)]
    xs, pf = pitch_ac.to_pitch(ys, sr, 0.01, 60, 1000); f0 = float(np.median(pf[pf > 0]))
    h = FA.harm(ys, sr, f0); h -= np.nanmax(h); fk = f0 * np.arange(1, len(h) + 1)
    res['%%s %%d' %% (key, midi)] = [float(np.nanmedian(h[(fk >= a) & (fk < b)])) for a, b in FA.BANDS]
print('JSON' + json.dumps(res))
'''


def run(env, jobs):
    code = CHILD % dict(proto=PROTO, here=HERE, jobs=jobs)
    p = subprocess.run([sys.executable, '-I', '-c', code], env=env, capture_output=True, text=True)
    for ln in p.stdout.splitlines():
        if ln.startswith('JSON'): return json.loads(ln[4:])
    raise RuntimeError(p.stderr[-2000:])


if __name__ == '__main__':
    fits_f = sys.argv[1] if os.path.isabs(sys.argv[1]) else os.path.join(HERE, sys.argv[1]); tag = sys.argv[2] if len(sys.argv) > 2 else ''
    fits = json.load(open(fits_f)); jobs = [(k, WORD[k], m) for k, r in fits.items() for m, _ in r['cells']]
    env0 = dict(os.environ)
    env1 = dict(os.environ)
    if BODY == 'male':
        f = '/home/claude/data/d114/singx_%s%s.json' % (BODY, tag); json.dump({k: dict(x=r['x']) for k, r in fits.items()}, open(f, 'w'))
        env1['SPEAKER_SINGX'] = f
    else:
        import importlib.util
        sys.path.insert(0, PROTO)
        bj = json.load(open(os.path.join(PROTO, 'body.json')))
        cur = os.environ.get('SPEAKER_FEMV84') or (bj['SPEAKER_FEMV84']['value'] if isinstance(bj.get('SPEAKER_FEMV84'), dict) else bj.get('SPEAKER_FEMV84'))
        base = json.load(open(cur if os.path.isabs(cur) else os.path.join(PROTO, cur)))
        for k, r in fits.items(): base[k] = dict(base.get(k, {}), x=r['x'])
        f = '/home/claude/data/d114/femv_%s%s.json' % (BODY, tag); json.dump(base, open(f, 'w')); env1['SPEAKER_FEMV84'] = f
    was, now = run(env0, jobs), run(env1, jobs)
    out = {}
    for k, r in fits.items():
        for i, (m, c) in enumerate(r['cells']):
            j = '%s %d' % (k, m); real = np.array(r['real'][i]); sp = np.array(r['spread'][i])
            w, n, fm = np.array(was[j]), np.array(now[j]), np.array(r['bands'][i])
            out[j] = dict(real=real.tolist(), spread=sp.tolist(), engine_was=w.round(1).tolist(), engine_now=n.round(1).tolist(), fast_now=fm.tolist(),
                          miss=(n - fm).round(1).tolist(), err_was=float(np.sqrt(np.mean(((w - real) / sp) ** 2))), err_now=float(np.sqrt(np.mean(((n - real) / sp) ** 2))))
            print('%s %s MIDI %d  real %s\n   engine was %s  (rms %.2f spreads)\n   engine now %s  (rms %.2f)\n   fast said  %s' % (
                BODY, k, m, ' '.join('%6.1f' % z for z in real), ' '.join('%6.1f' % z for z in w), out[j]['err_was'],
                ' '.join('%6.1f' % z for z in n), out[j]['err_now'], ' '.join('%6.1f' % z for z in fm)), flush=True)
    json.dump(out, open(os.path.join(HERE, 'engine_%s%s.json' % (BODY, tag)), 'w'), indent=1)
