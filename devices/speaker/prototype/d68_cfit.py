"""d68: the coronals' tongue body fitted to real English. Target: the men's F2 change at the vowel's edge (15 ms from the
acoustic landmark, d67 D67_LM; median of GT speech / GT sung / NUS sung, CV and VC averaged) per vowel class. Ours,
static: the consonant's target laid on each vowel (tip opened 0.15 cm for t d n: the configuration just at the release;
s z dh as targets), F2 minus the vowel's. Free: each group's locus weight (g_cons D18 body, SPEAKER_LOCUSW), at the tip's
place on the ridge (SPEAKER_ALVPLACE 1.4) and CBODY 0 (a: English) — (b) adds the user's hard body on top.
    python3 d68_cfit.py   -> research/runs/d68/cfit.json"""
import os, sys, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd68'); os.makedirs(OUT, exist_ok=True)
D67 = os.path.join(HERE, '..', 'research', 'runs', 'd67')
CLS = {'front': ('ii', 'ih', 'eh', 'ae'), 'back': ('aa', 'ow1', 'uu', 'aw'), 'mid': ('ah',)}
GROUPS = {'alveolar_stop': ('t', 'd'), 'alveolar_nasal': ('n',), 'alveolar_fric': ('s', 'z'), 'dental': ('dh',)}


def real_targets():
    S = [json.load(open(os.path.join(D67, 'cbody_%s_traj_lm.json' % k))) for k in ('gt_speech', 'gt_sung', 'nus_sung')]
    T = {}
    for c in ('t', 'd', 'n', 's', 'z', 'dh'):
        for cls in CLS:
            v = []
            for side in ('CV', 'VC'):
                k = '%s %s %s' % (c, side, cls)
                m = [np.nanmedian(np.array(R[k])[:, 0]) for R in S if k in R and len(R[k]) >= 5]
                if m: v.append(np.median(m))
            if v: T[(c, cls)] = float(np.mean(v))
    return T


PROBE = r'''
import os, sys, json, numpy as np
sys.path.insert(0, %r)
import score as S, g_cons as GC, sv_fit
T = S.targets(); out = {}
for c in ('t', 'd', 'n', 's', 'z', 'dh'):
    for cls, vs in %r.items():
        d = []
        for v in vs:
            if v not in T: continue
            A, L = S.frame_areas(T[v], 47); fv = sv_fit.formants4(A, L)
            x = GC.target(c, T[v])
            if c in ('t', 'd', 'n'):
                s0 = GC.ALVPLACE if GC.ALVPLACE > 0 else GC.S_ALV; P, n_ = GC._at(s0); x = np.array(x); x[5:7] = P + n_ * 0.15
            A, L = S.frame_areas(x, 47); f = sv_fit.formants4(A, L); d.append(f[1] - fv[1])
        out['%%s %%s' %% (c, cls)] = float(np.mean(d))
print(json.dumps(out))
''' % (HERE, CLS)


def probe(env):
    e = dict(os.environ, **env)
    r = subprocess.run([sys.executable, '-c', PROBE], env=e, capture_output=True, text=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


if __name__ == '__main__':
    R = real_targets(); base = dict(SPEAKER_ALVPLACE='1.4', SPEAKER_CBODY='0')
    print('real dF2 targets', {'%s %s' % k: round(v) for k, v in R.items()})
    best = {}
    for g, cs in GROUPS.items():
        rows = []
        for w in (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
            P = probe(dict(base, SPEAKER_LOCUSW=json.dumps({g: w})))
            err = [P['%s %s' % (c, cls)] - R[(c, cls)] for c in cs for cls in CLS if (c, cls) in R]
            rows.append((float(np.sqrt(np.mean(np.square(err)))), w, {k: round(v) for k, v in P.items() if k.split()[0] in cs}))
            print('%-15s w %.2f rms %4.0f  ours %s' % (g, w, rows[-1][0], rows[-1][2]), flush=True)
        best[g] = min(rows)[1]
    print('fitted weights', best)
    json.dump(dict(real={'%s %s' % k: v for k, v in R.items()}, weights=best), open(os.path.join(OUT, 'cfit.json'), 'w'), indent=1)
