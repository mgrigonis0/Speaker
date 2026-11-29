"""d56 step 2: the glottal turbulence's onset. The vowel's glottal jet is laminar (Re under ~1200, d55): V2_GJGATE makes
its noise grow from zero above Re_c, and V2_GJENV lets the noise amplitude follow the jet only as fast as its eddies
develop (a turbulence onset over time, not per sample). Scored on: a held aa (between-harmonic floor 0-4 kHz and HNR,
d55; singer -34.1 / 26.5), the suite lines with voiceless -> voiced joins and h (clicks, d39), with the cluster timing.
    python3 d56_noisefit.py     -> research/runs/d56/noisefit.json"""
import os, sys, json, subprocess, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d55_noise as N, d39_click as K
from scipy.io import wavfile
def rd(f):
    sr, x = wavfile.read(f); x = x.astype(float); return (x.mean(1) if x.ndim > 1 else x), sr
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd56'); FN = os.path.join(OUT, 'noisefit.json')
TMP = os.environ.get('D55_TMP', '/tmp')
ONLY = 'n1,sw,m7,m6,m5,coat,n6,sells'
BASE = dict(SPEAKER_FFHAND='0', SPEAKER_C1LAG='0.4', SPEAKER_XART2_KF='0.2')      # step 1's cluster timing (D56S)
GRID = [dict()] + [dict(V2_GJGATE=str(rc), V2_GJENV=str(e)) for rc in (1200, 900) for e in (0, 100, 300, 1000)]
GRID += [dict(V2_GJGATE='1200', V2_GJSUB=str(b)) for b in (0.1, 0.2, 0.35, 0.5)]
R = json.load(open(FN)) if os.path.exists(FN) else {}
for g in GRID:
    tag = 'D56N_' + ('_'.join('%s%s' % (k[3:].lower(), v) for k, v in g.items()) or 'base')
    if tag in R: continue
    env = dict(os.environ, SUITE_SET='3', **BASE, **g)
    fn = os.path.join(TMP, tag + '_ah.wav')
    subprocess.run([sys.executable, '-c', N.PROBE, '{ɑ}', repr([(48, 2.5)]), fn], env=env, cwd=HERE, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    s = N.summary([fn])
    subprocess.run([sys.executable, 'd46_rend.py', tag], env=dict(env, ONLY=ONLY), cwd=HERE, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ev = {}
    for w in sorted(glob.glob(os.path.join(HERE, '..', 'renders', 'asr', tag, '*.wav'))):
        x, sr = rd(w); ev[os.path.basename(w)[:-4]] = len(K.events(x, sr))
    R[tag] = dict(env=g, hnr=s['hnr'], floor=s['floor'], top=s['b16_20'], clicks=sum(ev.values()), per=ev)
    json.dump(R, open(FN, 'w'), indent=1)
    print('%-34s floor %6.1f  HNR %5.1f  16-20k %6.1f  clicks %2d %s' % (tag, s['floor'], s['hnr'], s['b16_20'], sum(ev.values()), ev), flush=True)
