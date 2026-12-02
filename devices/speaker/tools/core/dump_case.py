#!/usr/bin/env python3
"""Capture what the numba kernel (v2.run) receives for one sung case and write it for the C++ port (v2core.h) to run on
the same inputs; then render the numba output for comparison.

    python3 dump_case.py OUTDIR [text] [midi] [seconds]        (default: "ah", 50, 2.0)

OUTDIR/manifest.txt lists one array per line: name dtype rows cols (raw little-endian files OUTDIR/<name>.bin);
OUTDIR/ref_out.bin is numba's out[] (the radiated outflow per sample at 176.4 kHz, before d/dt and resampling)."""
import os
import sys

import numpy as np

PROTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "prototype")
sys.path.insert(0, PROTO)
os.chdir(PROTO)
os.environ["SPEAKER_CORE"] = "numba"   # the case is numba's: the C++ is what gets compared
import cfg  # noqa: F401,E402
import v2  # noqa: E402
import voice  # noqa: E402

out_dir = sys.argv[1]
text = sys.argv[2] if len(sys.argv) > 2 else "ah"
midi = float(sys.argv[3]) if len(sys.argv) > 3 else 50.0
dur = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
os.makedirs(out_dir, exist_ok=True)

cap = {}
orig = v2.run


def wrap(*a, **k):
    if "a" not in cap:
        cap["a"] = a
        cap["out"] = orig(*a, **k)
        return cap["out"]
    return orig(*a, **k)


v2.run = wrap
nsyl = len(__import__("lyrics").default_notes(text))
voice.sing(text, [(midi, dur / nsyl)] * nsyl)
a = cap["a"]
names = orig.py_func.__code__.co_varnames[:orig.py_func.__code__.co_argcount]
arg = dict(zip(names, a))

man = []


def put(name, x, dtype):
    x = np.ascontiguousarray(np.asarray(x, dtype=dtype))
    rows = x.shape[0] if x.ndim >= 1 else 1
    cols = x.shape[1] if x.ndim == 2 else 1
    x.tofile(os.path.join(out_dir, name + ".bin"))
    man.append("%s %s %d %d" % (name, "f64" if dtype == np.float64 else "i64", rows, cols))


for nm in ("Af", "Am", "Lf", "Lm", "vpf", "vpm", "a0s", "qs", "pls", "noise", "anoise", "teeth", "cA", "cl", "cper",
           "Mw", "Bw", "Kw", "eL", "eR", "kf", "kb", "kbl", "fp"):
    put(nm, arg[nm], np.float64)
put("eaux", arg["eaux"], np.float64)
put("pgs", arg["pgs"] if arg["pgs"] is not None else np.zeros(arg["N"]), np.float64)
put("pcx", arg["pcx"] if arg.get("pcx") is not None else np.zeros(len(arg["E"])), np.float64)   # d72
for nm in ("cwall", "wm", "E", "rel_idx"):
    put(nm, arg[nm], np.int64)
scal = dict(N=arg["N"], spf=arg["spf"], ncell=arg["ncell"], kglot=arg["kglot"], klip=arg["klip"], knos=arg["knos"],
            jad=arg["jad"], jaq=arg["jaq"], jlab=arg["jlab"], floor=arg["floor"], bll=arg["bll"], LG0=arg["LG0"],
            rrk=arg["rrk"], glo=arg["glo"], wallg=arg["wallg"], walld=arg["walld"], gjet=arg["gjet"], jtol=arg["jtol"],
            kin=int(arg["kin"]), slit=int(arg["slit"]), wrad=int(arg["wrad"]), asplp=int(arg["asplp"]),
            branch=int(arg["branch"]), gate=arg["gate"], src=arg["src"], glim=arg["glim"], radkin=arg["radkin"],
            labfc=arg["labfc"], jfrom=arg["jfrom"], gfall=arg["gfall"], disp=int(arg["disp"]), npk=arg["npk"],
            kleak=arg["kleak"], vexp_any=int(np.any(arg["vexp"])), tst_none=int(arg["tst"] is None),
            jlabs_none=int(arg["jlabs"] is None), pclo=arg.get("pclo", 0.0), pchi=arg.get("pchi", 0.0))
with open(os.path.join(out_dir, "scalars.txt"), "w") as f:
    for k, v in scal.items():
        f.write("%s %r\n" % (k, float(v)))
with open(os.path.join(out_dir, "manifest.txt"), "w") as f:
    f.write("\n".join(man) + "\n")
o, ug, ag, _ = cap["out"]
np.asarray(o, np.float64).tofile(os.path.join(out_dir, "ref_out.bin"))
np.asarray(ug, np.float64).tofile(os.path.join(out_dir, "ref_ug.bin"))
print("dumped %s: N %d (%.2f s), ncell %d, cells %d, edges %d" % (out_dir, arg["N"], arg["N"] / v2.FS, arg["ncell"],
                                                               len(arg["cA"]), len(arg["E"])))
