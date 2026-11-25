"""Render the suite lines (SUITE_SET 3) for TAG under the environment into renders/asr/TAG, 2 at a time, skipping lines
already there; ONLY=k1,k2 limits the lines.   SPEAKER_X=.. python3 d46_rend.py TAG"""
import os, sys, subprocess
os.environ['SUITE_SET'] = '3'
sys.path.insert(0, '.')
import d41_skinfit as K, asr_suite as S
tag = sys.argv[1]; d = os.path.join(K.S_, tag); os.makedirs(d, exist_ok=True)
env = dict(os.environ, SPEAKER_SKIN='{}')
only = os.environ.get('ONLY'); todo = [k for k in S.SUITE if not os.path.exists(os.path.join(d, k + '.wav')) and (not only or k in only.split(','))]
procs = []
for k in todo:
    procs.append(subprocess.Popen([sys.executable, '-c', K.ONE, k, os.path.join(d, k + '.wav')], env=env, cwd=K.HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    while sum(p.poll() is None for p in procs) >= 2:
        procs[[p.poll() is None for p in procs].index(True)].wait()
for p in procs: p.wait()
print(tag, len(os.listdir(d)))
