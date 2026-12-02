#!/usr/bin/env python3
"""Build the device's render bundle (prototype 1, 2026-12-02): a portable Python, the model's libraries and the model
itself, in one folder that the Max device runs as a separate program next to Live. Nothing is installed on the user's
Mac and nothing connects anywhere: the device starts `speaker-render job.json out.wav` and reads the .wav.

    python3 build_bundle.py --python PY_TARBALL --ruthven RUTHVEN_DIR --out OUT [--platform macos-x86_64|host]

PY_TARBALL: a python-build-standalone "install_only" tarball (relocatable CPython).
RUTHVEN_DIR: the unpacked Ruthven et al. 2023 masks (Zenodo 10046815, CC BY), the folder holding GT_Segmentations.
--platform macos-x86_64 (the CI) downloads the Intel Mac wheels for macOS 10.13-10.15+ (OpenBLAS builds, as on Linux;
pip would otherwise pick numpy / scipy builds that need macOS 14); host installs for the machine it runs on (tests here).

The folder:
    OUT/Speaker/python/            the interpreter and the pinned libraries (requirements.txt)
    OUT/Speaker/model/prototype/   the model's code and settings (every top-level .py / .json, out/*.npy)
    OUT/Speaker/model/renders/     every fitted table at the top of renders/ (settings such as the voice open others)
    OUT/Speaker/model/research/... the other files a render opens (found by tracing renders)
    OUT/Speaker/model/data/ruthven/                   the MRI masks a render opens
    OUT/Speaker/speaker-render     the launcher the device calls
    OUT/Speaker/LICENSES.md
What to copy beyond the code is found by rendering COVERAGE with an audit hook and keeping every repository / data file
that was opened, so the bundle follows the model when it starts reading a new table. The last step renders from the
finished bundle (tools/bundle/check_bundle.py) so a missing file fails the build."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEV = HERE.parent.parent                      # devices/speaker
PROTO = DEV / "prototype"
REQ = HERE / "requirements.txt"
# lines that between them use every kind of sound the planner knows (vowels, stops, fricatives incl. s / z / sh / th,
# nasals incl. ng, l, r, w, y, h, clusters), so the trace sees every table a render can open
COVERAGE = [
    "Give me the moon",
    "Sweet wine, the long road home is calling",
    "She thought the village judge was rough and cheap",
    "Yellow birds flew over zero hidden fences",
    "Now's a time to write",
]
MAC_PLATFORMS = ["macosx_10_15_x86_64", "macosx_10_14_x86_64", "macosx_10_13_x86_64", "macosx_10_9_x86_64"]

TRACE = r'''
import os, sys, json
proto, out = sys.argv[1], sys.argv[2]
lines = json.loads(sys.argv[3])
opened = set()
def hook(ev, args):
    if ev == "open" and args and isinstance(args[0], str):
        opened.add(os.path.realpath(args[0]))
sys.addaudithook(hook)
sys.path.insert(0, proto); os.chdir(proto)
import cfg  # noqa
import lyrics as LY, voice
for t in lines:
    voice.sing(t, LY.default_notes(t))
    print("traced", repr(t), flush=True)
json.dump(sorted(opened), open(out, "w"), indent=0)
'''


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--python", required=True)
    ap.add_argument("--ruthven", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--platform", default="macos-x86_64", choices=["macos-x86_64", "host"])
    ap.add_argument("--core", help="libspkcore (.dylib / .so): the physics in C++, next to v2.py (without it: numba)")
    a = ap.parse_args()
    out = Path(a.out).resolve() / "Speaker"
    ruth = Path(a.ruthven).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    # 1. the interpreter (the tarball holds one folder, python/)
    with tarfile.open(a.python) as tf:
        tf.extractall(out, filter="data") if hasattr(tarfile, "data_filter") else tf.extractall(out)
    py = out / "python" / "bin" / "python3"
    assert py.exists(), "no python/bin/python3 in the tarball"

    # 2. the libraries, pinned
    pipenv = dict(os.environ, PIP_DISABLE_PIP_VERSION_CHECK="1")
    if a.platform == "macos-x86_64":
        wh = Path(a.out).resolve() / "wheels"
        plats = sum([["--platform", p] for p in MAC_PLATFORMS], [])
        run([py, "-m", "pip", "download", "-q", "--only-binary=:all:", "--python-version", "3.13", *plats,
             "-d", wh, "-r", REQ], env=pipenv)
        run([py, "-m", "pip", "install", "-q", "--no-index", "--find-links", wh, "-r", REQ], env=pipenv)
    else:
        run([py, "-m", "pip", "install", "-q", "-r", REQ], env=pipenv)

    # 3. the model's code and settings
    mp = out / "model" / "prototype"
    (mp / "out").mkdir(parents=True)
    for f in sorted(PROTO.iterdir()):
        if f.is_file() and f.suffix in (".py", ".json"):
            shutil.copy2(f, mp / f.name)
    for f in sorted((PROTO / "out").glob("*.npy")):
        shutil.copy2(f, mp / "out" / f.name)
    if a.core:      # the render's physics in C++ (source/core/v2run.h through source/projects/spkcore)
        shutil.copy2(a.core, mp / os.path.basename(a.core))
    # the CMU Pronouncing Dictionary (BSD-2) with its licence, read by lyrics.py
    shutil.copytree(PROTO / "data" / "cmudict", mp / "data" / "cmudict")
    # every fitted table at the top of renders/ (~9 MB): settings the trace does not use open others (V2_VOICE reads
    # pitch_map_s<voice>.json), and the device will expose such settings
    (out / "model" / "renders").mkdir(parents=True)
    for f in sorted((DEV / "renders").glob("*.json")):
        shutil.copy2(f, out / "model" / "renders" / f.name)

    # 4. the tables and masks a render opens, found by rendering COVERAGE with the bundle's own Python
    tr = Path(a.out).resolve() / "trace.json"
    tracer = Path(a.out).resolve() / "trace_render.py"
    tracer.write_text(TRACE)
    env = dict(os.environ, RUTHVEN_DIR=str(ruth), PYTHONDONTWRITEBYTECODE="1")
    run([py, tracer, PROTO, tr, json.dumps(COVERAGE)], env=env)
    dev_real, ruth_real = os.path.realpath(DEV), os.path.realpath(ruth)
    kept = []
    for p in json.load(open(tr)):
        if "__pycache__" in p or p.endswith((".py", ".pyc")):
            continue
        if p.startswith(ruth_real + os.sep):
            dst = out / "model" / "data" / "ruthven" / os.path.relpath(p, ruth_real)
        elif p.startswith(dev_real + os.sep):
            rel = os.path.relpath(p, dev_real)
            if rel.startswith("prototype" + os.sep):
                continue   # copied above (the top level), or a scratch file
            dst = out / "model" / rel
        else:
            continue       # the interpreter's own files, /proc, /etc
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            shutil.copy2(p, dst)
        kept.append(os.path.relpath(dst, out))
    (out / "model" / "BUNDLED_FILES.txt").write_text("\n".join(sorted(kept)) + "\n")
    print("kept %d traced files" % len(kept), flush=True)

    # 5. the launcher (sh, as Max's node.script spawns it): the bundle's own Python, isolated from any Python the
    #    user has (-s: no user site-packages; PYTHONHOME / PYTHONPATH cleared), the masks from the bundle
    launcher = out / "speaker-render"
    launcher.write_text("""#!/bin/sh
# Speaker's render program: speaker-render job.json out.wav   (or --selftest out.wav). Runs entirely on this computer.
D="$(cd "$(dirname "$0")" && pwd)"
unset PYTHONHOME PYTHONPATH PYTHONSTARTUP
export RUTHVEN_DIR="$D/model/data/ruthven"
exec "$D/python/bin/python3" -s "$D/model/prototype/render_job.py" "$@"
""")
    launcher.chmod(0o755)
    shutil.copy2(HERE / "LICENSES.md", out / "LICENSES.md")
    print("bundle ready:", out, flush=True)


if __name__ == "__main__":
    main()
