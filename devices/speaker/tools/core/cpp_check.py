#!/usr/bin/env python3
"""The render's physics in C++ (libspkcore) against the numba kernel (v2.run), line by line.

For each line (and each knob setting) the planner runs once; every physics call is made by both kernels on the same
inputs and their outputs compared (radiated sound, glottal flow, glottal area: dB re the signal), then the whole
render is made both ways (the ear listens to its own kernel's sound) and the takes compared in 16-bit samples.

    python3 cpp_check.py [--quick] [--lib PATH]          exit 1 if any call differs by more than -150 dB
"""
import json
import os
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.join(HERE, "..", "..", "prototype")

# lines that between them use every kind of sound the planner knows (build_bundle's COVERAGE), the user's takes
LINES = [
    ("Give me the moon", [50, 52, 53, 55]),
    ("Sweet wine, the long road home is calling", [50, 52, 53, 55, 53, 52, 50, 48, 50]),
    ("She thought the village judge was rough and cheap", [48, 50, 52, 53, 52, 50, 48, 47, 48, 50]),
    ("Yellow birds flew over zero hidden fences", [45, 47, 48, 50, 52, 53, 52, 50, 48, 47, 45, 47]),
    ("Now's a time to write", [50, 50, 52, 53, 55]),
    ("dance music christmas party", [55, 50, 52, 47, 48, 50, 55]),
]
# the device's knobs at their corners (render_job's settings)
SETTINGS = [
    {},
    {"V2_VOICE": -0.5, "V2_LARYNX": 1.6, "SPEAKER_BREATH_P": 12.0},
    {"V2_VOICE": 0.5, "V2_LARYNX": 0.0, "SPEAKER_SINGJAW": 1.0, "V2_AADD": 0.12, "SPEAKER_CBODY": 1.0, "SPEAKER_VIB2_EXT": 50},
    {"V2_GEO_CHINK": 0.0, "SPEAKER_BREATH_P": 2.0, "SPEAKER_CBODY": 0.0},
]

CALLS = r'''
import os, sys, json, pickle, numpy as np
sys.path.insert(0, os.getcwd())
import cfg, v2, voice
text, notes, path = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3]
names = v2.run.py_func.__code__.co_varnames[:v2.run.py_func.__code__.co_argcount]
res = []
orig = v2.run_any
def both(*a):
    os.environ['SPEAKER_CORE'] = 'cpp'; v2.CORE_MODE = 'cpp'
    c = orig(*a)
    ref = v2.run(*a)
    r = []
    for x, y in zip(c[:3], ref[:3]):
        e = np.sqrt(np.mean((np.asarray(x) - np.asarray(y)) ** 2)) / max(np.sqrt(np.mean(np.asarray(y) ** 2)), 1e-300)
        r.append(float(20 * np.log10(e + 1e-300)) if np.all(np.isfinite(x)) else 999.0)
    res.append(r)
    return ref
v2.run_any = both
voice.sing(text, [tuple(n) for n in notes])
json.dump(res, open(path, 'w'))
'''


def render(text, notes, settings, core, out, lib):
    job = {"text": text, "notes": [[m, 0.4] for m in notes], "settings": settings}
    jf = out + ".job.json"
    json.dump(job, open(jf, "w"))
    env = dict(os.environ, SPEAKER_CORE=core)
    if lib: env["SPEAKER_CORE_LIB"] = lib
    t = time.time()
    p = subprocess.run([sys.executable, "render_job.py", jf, out], cwd=PROTO, env=env, capture_output=True, text=True)
    if p.returncode != 0 or "speaker: done" not in p.stdout:
        raise RuntimeError(p.stdout[-500:] + p.stderr[-2000:])
    return time.time() - t


def main():
    quick = "--quick" in sys.argv
    lib = sys.argv[sys.argv.index("--lib") + 1] if "--lib" in sys.argv else None
    from scipy.io import wavfile
    worst = -1e9; tn = tc = 0.0; tmp = tempfile.mkdtemp()
    cases = [(l, s) for s in (SETTINGS[:2] if quick else SETTINGS) for l in (LINES[:3] if quick else LINES)]
    for (text, notes), st in cases:
        env = dict(os.environ)
        for k, v in st.items(): env[k] = str(v)
        if lib: env["SPEAKER_CORE_LIB"] = lib
        rf = os.path.join(tmp, "calls.json")
        p = subprocess.run([sys.executable, "-c", CALLS, text, json.dumps([[m, 0.4] for m in notes]), rf], cwd=PROTO,
                           env=env, capture_output=True, text=True)
        if p.returncode != 0:
            print("FAIL", text, st, p.stderr[-1500:]); return 1
        calls = json.load(open(rf))
        w = max(max(r) for r in calls)
        worst = max(worst, w)
        a, b = os.path.join(tmp, "n.wav"), os.path.join(tmp, "c.wav")
        tn += render(text, notes, st, "numba", a, lib); tc += render(text, notes, st, "cpp", b, lib)
        x = wavfile.read(a)[1].astype(int); y = wavfile.read(b)[1].astype(int)
        n = min(len(x), len(y)); lsb = int(np.abs(x[:n] - y[:n]).max()) if n else -1
        print("%-48s %-60s calls %d, worst %7.1f dB; take %s, max %d LSB" % (
            text[:48], json.dumps(st)[:60], len(calls), w, "same length" if len(x) == len(y) else "LENGTH DIFFERS", lsb), flush=True)
    print("worst call: %.1f dB re the signal (limit -150); renders: numba %.1f s, C++ %.1f s (x %.2f)" % (worst, tn, tc, tn / max(tc, 1e-9)))
    return 0 if worst < -150 else 1


if __name__ == "__main__":
    sys.exit(main())
