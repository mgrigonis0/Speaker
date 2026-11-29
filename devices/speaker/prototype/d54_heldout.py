"""d54: the learned consonant timing on the 22 held-out suite lines: all changes together (D54C) and each change alone
(D54_<kind>_<group>), each rendered with today's default (D53K) underneath. Writes research/runs/d54/cb_*.json (the
adj files) and renders/asr/<TAG>; then asr_suite --norender, asr_lp and d39_click score them.
    python3 d54_heldout.py [STATE.json PREFIX]   (default: cbrain.json, D54)"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd54')
ST = sys.argv[1] if len(sys.argv) > 1 else 'cbrain.json'; PRE = sys.argv[2] if len(sys.argv) > 2 else 'D54'
J = json.load(open(os.path.join(OUT, ST))); adj = J['adj']
sets = {PRE + 'C': adj}
for kind in adj:
    for g, v in adj[kind].items():
        a = {'hold': {}, 'tin': {}}; a[kind][g] = v; sets['%s_%s_%s' % (PRE, kind, g)] = a
tags = []
for tag, a in sets.items():
    fn = os.path.join(OUT, 'cb_%s.json' % tag); json.dump({'adj': a}, open(fn, 'w'), indent=1)
    env = dict(os.environ, SPEAKER_CBRAIN=fn, SUITE_SET='3')
    subprocess.run([sys.executable, 'd46_rend.py', tag], env=env, cwd=HERE, check=True)
    subprocess.run([sys.executable, 'asr_suite.py', tag, '--norender'], env=env, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tags.append(tag); print('rendered', tag, a, flush=True)
print(' '.join(tags))
