"""d34: voice colours on one line: each colour = physical knobs (env) over a voice type. python3 colours_demo.py
[line n6] [voice baritone] -> renders/voices/colour_<line>_<voice>_<colour>.wav + Whisper, research/runs/d34/colours_<line>_<voice>.json
Colours (all physical): breathy = rest glottal gap (V2_AADD 0.08 cm^2: a posterior chink); pressed = more breath at a
closed rest (SPEAKER_BREATH_P 8); dark = larynx lowered 1.6 cm (V2_LARYNX; singing default 0.8, Mainka 2015); bright =
speech larynx (V2_LARYNX 0); ring = narrower epilarynx (V2_EPI_A 0.2: the singer's formant cluster, Sundberg 1974);
vibrato = the men's 5.2 Hz / 0.2 st (SPEAKER_VIB 1); big = tract of the next type down (V2_VOICE_T - 0.25: formants
lower, pitch range kept); small = V2_VOICE_T + 0.25."""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(HERE, 'voices.json')))
line = sys.argv[1] if len(sys.argv) > 1 else 'n6'; voice = sys.argv[2] if len(sys.argv) > 2 else 'baritone'
s = float(V[voice]['V2_VOICE'])
C = {'plain': {}, 'breathy': {'V2_AADD': '0.08'}, 'breathy_pg': {'V2_AADD': '0.08', 'V2_PGAP': '0.08'}, 'airy': {'V2_AADD': '0.04', 'V2_PGAP': '0.04'}, 'pressed': {'SPEAKER_BREATH_P': '8'}, 'dark': {'V2_LARYNX': '1.6'},
     'bright': {'V2_LARYNX': '0'}, 'ring': {'V2_EPI_A': '0.2'}, 'vibrato': {'SPEAKER_VIB': '1'},
     'big': {'V2_VOICE_T': str(s - 0.25), 'V2_VOICE_F': str(s)}, 'small': {'V2_VOICE_T': str(s + 0.25), 'V2_VOICE_F': str(s)}}
only = sys.argv[3].split(',') if len(sys.argv) > 3 else list(C)
OUT = os.path.join(HERE, '..', 'renders', 'voices'); os.makedirs(OUT, exist_ok=True)
code = open(os.path.join(HERE, 'voices_demo.py')).read().split("code = r'''")[1].split("'''")[0]
res = {}
for c in only:
    fn = os.path.join(OUT, 'colour_%s_%s_%s.wav' % (line, voice, c))
    env = dict(os.environ, V2_VOICE=str(s), **C[c])
    r = subprocess.run([sys.executable, '-c', code % (HERE, line, V[voice]['mid'], fn, fn)], env=env, capture_output=True, text=True)
    try: res[c] = dict(json.loads(r.stdout.strip().splitlines()[-1]), env=C[c])
    except Exception: res[c] = dict(err=r.stderr[-300:])
    print(c, res[c], flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd34', 'colours_%s_%s.json' % (line, voice)), 'w'), indent=1)
