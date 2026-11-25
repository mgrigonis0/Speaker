"""d45: with the posterior gap (V2_PGAP) the first part of every abduction opens the cartilaginous chink, so the z's and
the phrase-initial h's openings (fitted before it) need refitting: render the suite lines that have them, measure the
tokens, report z (voiced, level re vowel, 4-6 / 6-8 / 8-11 kHz) and h after a pause (voiced) vs the singers.
    python3 d45_zhfit.py TAG 'ENV=..'"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1]; env = dict(os.environ, SUITE_SET='3', ONLY='m0,n5,sells,n4,sw,m1,n3,n6,m5,n2,m6')
for kv in (sys.argv[2].split() if len(sys.argv) > 2 else []): k, v = kv.split('='); env[k] = v
subprocess.run([sys.executable, '/tmp/claude-0/-home-claude/00ed067c-b60a-53c4-9149-ed19df44975f/scratchpad/rendm.py', tag], env=env, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run([sys.executable, 'd44_tokens.py', 'ours:' + tag], env=env, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
import pandas as pd
d = pd.read_parquet(os.path.join(HERE, '..', 'research', 'runs', 'd44', 'tokens_ours_%s.parquet' % tag))
z = d[d.ph == 'z']; h = d[(d.ph == 'hh') & (d.prev == 'sil')]; hv = d[(d.ph == 'hh') & (d.prev != 'sil')]
print(tag, 'z n %d voiced %.2f lev %.1f b3 %.1f b4 %.1f b5 %.1f | h after pause n %d voiced %.2f | h after voiced voiced %.2f lev %.1f' % (
    len(z), z.voiced.median(), z.lev_rel.median(), z.b3.median(), z.b4.median(), z.b5.median(), len(h), h.voiced.median(), hv.voiced.median(), hv.lev_rel.median()))
print('singers z voiced 0.53 lev -12.7 b3 -9.6 b4 -10.0 b5 -10.2 | h after pause voiced 0.10 | h after vowel 1.00 / -9.7')
