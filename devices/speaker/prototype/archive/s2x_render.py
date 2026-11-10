"""S2x listening A/B: the singer's vowel phrase at the default effort (5.7 cmH2O) and loud (10), for phonation
adduction LCA = IA 0.5 (current), 0.45 and 0.44 (S2x lever test). Prints per-note cents, closure snap and onset
rise (s3g_soft.report) and writes renders/s2x_<add>_<mid|loud>.mp3.
Usage (from prototype/): python3 s2x_render.py [adductions...]
"""
import sys, os, subprocess, json; sys.path.insert(0, '.')
import singer as S, s3g_soft as Q

PHRASE = [(50, 1.0, 'aa'), (52, 1.0, 'ey'), (53, 1.0, 'ii'), (52, 1.0, 'oo'), (50, 1.6, 'uu')]
TAG0 = S.ENGINE_TAG


def render(add, P0, label):
    S.POSTURE = dict(S.POSTURE, LCA=add, IA=add)
    S.ENGINE_TAG = TAG0.replace('_lca.5', f'_lca{add}')
    y, log = S.sing(PHRASE, P0=P0)
    r = Q.report(y, PHRASE, f'add {add} P0 {P0}')
    name = f's2x_{add}_{label}'
    S.save(y, name + '.wav')
    d = os.path.join(S.HERE, '..', 'renders')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(d, name + '.wav'), '-b:a', '160k',
                    os.path.join(d, name + '.mp3')], check=True)
    os.remove(os.path.join(d, name + '.wav'))
    return dict(cents=[round(float(c), 1) for c in r['cents']], snap=round(float(r['snap']), 2),
                snap_max=round(float(r['snap_max']), 2), rise_ms=round(float(r['rise_ms'])),
                pressures=[round(float(p), 2) for p in log['Pn']])


if __name__ == '__main__':
    adds = [float(a) for a in sys.argv[1:]] or [0.5, 0.45, 0.44]
    out = {}
    for a in adds:
        for P0, lab in ((5.7, 'mid'), (10.0, 'loud')):
            out[f'{a}_{lab}'] = render(a, P0, lab); print(out[f'{a}_{lab}'], flush=True)
    json.dump(out, open(os.path.join(S.HERE, '..', 'renders', 's2x_render.json'), 'w'), indent=1)
