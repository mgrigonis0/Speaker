"""d57: the brain's glottis, trained on the sung men's voice onsets after voiceless consonants (d57_voice: the gap from the
consonant's end, a fricative's last loud frame or a stop's release, to periodic voicing within 10 dB of the vowel).
Lines 200-259 of d54's GTSinger phrases (60, the singer's own words and notes; none seen by d54 / d56's passes, none of
the 22 suite lines). Parameters per voiceless consonant c in P T K S SH F TH (score.py SPEAKER_GBRAIN): 'readd' (a scale
of the rules' re-adduction time) and 'shift' (s; the re-adduction's start, < 0 earlier).
Separable design: each pass applies ONE (readd, shift) to all seven consonants; each consonant's own joins (c>V, c>S)
show what it did there. Per consonant the setting nearest the singers is chosen, then the combination is rendered and
guarded: rejected if whole-line clarity (asr_lp) loses more than GUARD_MEAN on the mean or GUARD_WORST on the mean of the
4 worst lines (the judge's per-line jitter is 0.025, d56). A failed guard backs consonants off to the rules one at a
time, the largest change first. Then one refinement round around each choice. Resumable; runs in chunks (--max N passes).
    D57_ENV='K=V,...' python3 d57_gbrain.py [--max N]      -> research/runs/d57/gbrain.json"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d54_lines as DL, d57_voice as V
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd57'); FN = os.path.join(OUT, 'gbrain.json')
CONS = ('P', 'T', 'K', 'S', 'SH', 'F', 'TH')
GRID = [(r, s) for r in (1.0, 0.5, 0.25) for s in (0.0, -0.01, -0.02, -0.035)]
A, B = 200, 260
GUARD_MEAN, GUARD_WORST = -0.02, -0.10
ENV = dict(kv.split('=', 1) for kv in os.environ.get('D57_ENV', '').split(',') if kv)
TMP = os.environ.get('D54_TMP', '/tmp')


def _render(r):
    os.environ.setdefault('SUITE_SET', '3')
    import voice, lyrics as LY, score as SC, d44_corpus as C
    from scipy.io import wavfile
    notes = [tuple(n) for n in r['notes']]
    y, sr, art, M = voice.sing(r['text'], notes)
    y = np.nan_to_num(np.asarray(y, float)); y = y / (np.abs(y).max() + 1e-9) * 0.89
    fn = os.path.join(TMP, 'd57g_%d_%d.wav' % (os.getpid(), abs(hash(r['text'])) % 10 ** 8))
    wavfile.write(fn, int(sr), (y * 32767).astype(np.int16))
    n_, vt, ev, T = SC.timeline(LY.parse(r['text'], notes))
    return fn, C.plan_phones(vt, ev, T)


def run(adj, lines):
    """render the lines with this glottal brain: per-line clarity and the voice-onset groups"""
    import multiprocessing as mp, asr_lp
    from scipy.io import wavfile
    tmp = os.path.join(OUT, 'gbrain_try_%d.json' % os.getpid()); json.dump({'adj': adj}, open(tmp, 'w'))
    env = dict(ENV, SPEAKER_GBRAIN=tmp); old = {k: os.environ.get(k) for k in env}; os.environ.update(env)
    try:
        with mp.get_context('fork').Pool(2) as pool: res = pool.map(_render, lines)
    finally:
        for k, v in old.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
    lp = []; R = {}
    for (fn, ph), r in zip(res, lines):
        lp.append(asr_lp.logprob(fn, r['text']))
        sr, x = wavfile.read(fn); V.measure(x.astype(float) / 32768.0, sr, ph, R); os.remove(fn)
    G = {k: np.array(v)[:, :2].tolist() for k, v in R.items()}
    return lp, G


def closs(G, S, c):
    """consonant c's distance to the singers: |median gap difference| (ms) + 0.5 |median low difference| (dB), over its
    groups c>V and c>S where both have data (ours n >= 2, singers n >= 20), weighted by ours' n"""
    num = den = 0.0
    for nx in ('V', 'S'):
        k = '%s>%s' % (c.lower(), nx)
        if k not in G or k not in S or len(G[k]) < 2 or S[k]['n'] < 20: continue
        g = np.array(G[k]); n = min(len(g), 20)
        num += n * (abs(np.median(g[:, 0]) - S[k]['gap'][1]) + 0.5 * abs(np.nanmedian(g[:, 1]) - S[k]['low'][1])); den += n
    return num / den if den else None


def tloss(G, S):
    v = [closs(G, S, c) for c in CONS]; v = [x for x in v if x is not None]
    return float(np.mean(v)) if v else None


def guard(lp, base_lp):
    d = np.asarray(lp) - np.asarray(base_lp)
    return float(d.mean()), float(np.sort(d)[:4].mean())


def adj_of(choice):
    return {'readd': {c: r for c, (r, s) in choice.items() if r != 1.0}, 'shift': {c: s for c, (r, s) in choice.items() if s != 0.0}}


if __name__ == '__main__':
    mx = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 999
    S = V.singers(); lines = json.load(open(DL.FN))[A:B]
    J = json.load(open(FN)) if os.path.exists(FN) else dict(env=ENV, lines=[A, B], passes={}, log=[])
    save = lambda: json.dump(J, open(FN, 'w'), indent=1)
    done = 0

    def get(name, adj):
        global done
        if name in J['passes']: return J['passes'][name]
        if done >= mx: print('chunk done (%d passes); rerun to continue' % done, flush=True); save(); sys.exit(0)
        t0 = time.time(); lp, G = run(adj, lines); done += 1
        P = dict(adj=adj, lp=lp, G=G, secs=round(time.time() - t0)); J['passes'][name] = P; save()
        base = J['passes'].get('rules')
        gm = guard(lp, base['lp']) if base else (0.0, 0.0)
        print('%-28s loss %5.1f  %s  clarity %+.3f worst4 %+.3f  (%d s)' % (name, tloss(G, S) or -1, ' '.join(
            '%s %4.1f' % (c, closs(G, S, c) or -1) for c in CONS), gm[0], gm[1], P['secs']), flush=True)
        return P

    base = get('rules', {})
    # 1. the grid, all consonants at once
    grid = {}
    for r, s in GRID:
        nm = 'grid r%.2f s%+.3f' % (r, s)
        grid[(r, s)] = base if (r, s) == (1.0, 0.0) else get(nm, {'readd': {c: r for c in CONS}, 'shift': {c: s for c in CONS}})
    # 2. per consonant: the grid point nearest the singers
    choice = {}
    for c in CONS:
        sc = [(closs(P['G'], S, c), rs) for rs, P in grid.items() if closs(P['G'], S, c) is not None]
        choice[c] = min(sc)[1] if sc else (1.0, 0.0)
    J['choice1'] = {c: list(v) for c, v in choice.items()}; save(); print('choice', choice, flush=True)
    # 3. the combination, guarded; back off the largest change first
    for it in range(len(CONS) + 1):
        nm = 'combo ' + ' '.join('%s%.2f%+.3f' % (c, *choice[c]) for c in CONS)
        P = get(nm, adj_of(choice)); gm = guard(P['lp'], base['lp'])
        if gm[0] >= GUARD_MEAN and gm[1] >= GUARD_WORST: break
        ch = [c for c in CONS if choice[c] != (1.0, 0.0)]
        if not ch: break
        big = max(ch, key=lambda c: (1 - choice[c][0]) * 0.035 + abs(choice[c][1]))
        print('guard failed (%+.3f, %+.3f): %s back to the rules' % (gm[0], gm[1], big), flush=True); choice[big] = (1.0, 0.0)
    J['choice2'] = {c: list(v) for c, v in choice.items()}; J['combo2'] = nm; save()
    # 4. refinement: per consonant, half steps around its choice (all consonants moved together, read per consonant)
    best = {c: (closs(P['G'], S, c), choice[c]) for c in CONS}
    for dr, ds in ((0.75, 0.0), (1.0, -0.005), (1.0, 0.005)):
        trial = {c: (max(0.1, min(1.0, choice[c][0] * dr)), min(0.0, choice[c][1] + ds)) for c in CONS}
        nm = 'refine ' + ' '.join('%s%.2f%+.3f' % (c, *trial[c]) for c in CONS)
        Q = get(nm, adj_of(trial)); gq = guard(Q['lp'], base['lp'])
        if gq[0] < GUARD_MEAN or gq[1] < GUARD_WORST: continue
        for c in CONS:
            l = closs(Q['G'], S, c)
            if l is not None and (best[c][0] is None or l < best[c][0] - 1.0): best[c] = (l, trial[c])
    final = {c: best[c][1] for c in CONS}
    nm = 'final ' + ' '.join('%s%.2f%+.3f' % (c, *final[c]) for c in CONS)
    P = get(nm, adj_of(final)); gm = guard(P['lp'], base['lp'])
    if gm[0] < GUARD_MEAN or gm[1] < GUARD_WORST:
        final = choice; nm = J['combo2']; P = J['passes'][nm]; print('final failed the guard; keeping the combination', flush=True)
    J['final'] = adj_of(final); J['final_pass'] = nm; save()
    json.dump({'adj': adj_of(final)}, open(os.path.join(OUT, 'gb_final.json'), 'w'), indent=1)
    print('done', adj_of(final), 'loss %.1f (rules %.1f)' % (tloss(P['G'], S), tloss(base['G'], S)), flush=True)
