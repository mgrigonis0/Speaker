#!/usr/bin/env python3
"""The live preview's tables (2026-12-02): what the body's planner gives the physics for a held vowel, at a grid of
the device's shape knobs, so the C++ preview (source/core/preview.h) never waits for Python while a knob turns.

    python3 make_preview_tables.py OUT.txt [--jobs 2]

Grid: voice (V2_VOICE) x larynx (V2_LARYNX, cm) x jaw (SPEAKER_SINGJAW, cm) x vowel (ah eh ee oo). Each (voice, larynx,
jaw) runs in its own process (the switches are read at import), plans each vowel held on REF_MIDI, takes the steady
middle frame and captures v2.run's inputs from a short synth of that frame (the network, its switches, the fold
parameters, the frame's areas / length / velum / teeth, the folds' rest gap) plus, at NOTES, the planner's pitch
command (pitch_command, without the ear's passes: the preview's pitch is the map's) and the breath's steady pressure.
The voice changes the network (the body's size), larynx and jaw only the areas.

Output: a plain text file the C++ reads without a parser library: "key n v1 v2 ..." lines, grouped by "point" lines."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.normpath(os.path.join(HERE, "..", "..", "prototype"))
VOICES = [-0.5, -0.25, 0.0, 0.25, 0.5]
LARYNX = [0.0, 0.4, 0.8, 1.2, 1.6]       # body default 0.8 (Mainka 2015's singers)
JAW = [0.0, 0.5, 1.0]                     # body default 0 (SINGJAW off)
VOWELS = [("ah", "ah[AA1]"), ("eh", "eh[EH1]"), ("ee", "ee[IY1]"), ("oo", "oo[UW1]")]
REF_MIDI = 50.0
# 2026-12-03 (user: the preview's CPU "we need those numbers down"): the trachea in 15 cells, not 45: a uniform tube,
# a third of the network; held ah / oo / ee / ey within 0.4 dB in every band to 8 kHz (renders, 45 vs 15 cells)
TRACH_N = int(os.environ.get("PREVIEW_TRACH_N", "15"))
NOTES = [38, 42, 46, 50, 54, 58, 62, 66]

WORKER = r'''
import os, sys, json, numpy as np
sys.path.insert(0, os.environ["PROTO"]); os.chdir(os.environ["PROTO"])
os.environ["SPEAKER_CORE"] = "numba"   # the wrap below captures numba's run
import cfg, v2, voice, score as SC
VOWELS = json.loads(os.environ["VOWELS"]); NOTES = json.loads(os.environ["NOTES"]); REF = float(os.environ["REF_MIDI"])
cap = {}
orig = v2.run
class Got(Exception): pass
def wrap(*a, **k):
    cap["a"] = a; raise Got()
v2.run = wrap
names = orig.py_func.__code__.co_varnames[:orig.py_func.__code__.co_argcount]
res = dict(vowels={})
cps = v2.CPS
for name, tok in VOWELS:
    M = voice.plan(tok, [(REF, 1.2)])
    art = SC.body_geometry(M)
    nf = len(art["lens"]); mid = nf // 2
    areas = np.asarray(art["aopen"], float); lens = np.asarray(art["lens"], float)
    k = 24                                                   # a short synth of the steady frame: the kernel's inputs
    row = areas[mid]
    res.setdefault("ncell_own", {})[name] = int(len(row))
    if os.environ.get("FIXN"):                               # one cell count per voice: the area function spread over it
        n_ = int(os.environ["FIXN"])
        row = np.interp(np.linspace(0, 1, n_), np.linspace(0, 1, len(row)), row)
    A = np.repeat(row[None, :], k, 0); L = np.repeat(lens[mid:mid + 1], k); vp = np.repeat(np.asarray(art["vp"], float)[mid:mid + 1], k)
    ad = np.repeat(np.asarray(art["addu"], float)[mid:mid + 1], k)
    teeth = np.repeat(np.asarray(art["teeth"], float)[mid:mid + 1], k, 0) if art.get("teeth") is not None else None
    f0r = 440.0 * 2 ** ((REF - 69) / 12)
    N = int(k / cps * v2.FS)
    try:
        v2.synth(A, L, vp, ad, np.full(k, f0r), np.full(N, 1.0), teeth=teeth)
    except Got:
        pass
    arg = dict(zip(names, cap["a"]))
    if name == VOWELS[0][0]:
        arg_net = arg
    n0 = N // 2
    fr = n0 / arg["spf"]; i0 = int(fr)
    v = dict(A=[float(x) for x in arg["Af"][i0][:arg["ncell"]]], Ltot=float(arg["Lf"][i0]), vp=float(arg["vpf"][i0]),
             tth=float(arg["teeth"][min(i0, len(arg["teeth"]) - 1)]), a0=float(arg["a0s"][n0]),
             pg=float(arg["pgs"][n0]) if arg["pgs"] is not None else 0.0, addu=float(ad[0]))
    # the pitch command (the map, no ear) and the breath's steady pressure at each note
    cmd, pl = [], []
    for m in NOTES:
        f0 = np.full(nf, 440.0 * 2 ** ((m - 69) / 12))
        c = np.asarray(SC.pitch_command(f0, areas, lens, cps), float)
        cmd.append(float(c[mid] / f0[mid]))
        Nn = int(nf / cps * v2.FS)
        P = np.asarray(SC.breath(f0, cps, Nn, t_voice=art.get("t_voice")), float)
        pl.append(float(P[Nn // 2]))
    v["cmd"] = cmd; v["pl"] = pl
    res["vowels"][name] = v
# the network and the kernel's switches, from the first vowel's capture (all vowels share the cell count FIXN)
arg = arg_net
net = {}
for nm in ("cA", "cl", "cper", "Mw", "Bw", "Kw", "eL", "eR", "kf", "kb", "kbl", "fp"):
    net[nm] = [float(x) for x in np.asarray(arg[nm], float)]
net["eaux0"] = [float(x) for x in np.asarray(arg["eaux"], float)[:, 0]]
net["pcx"] = [float(x) for x in (arg["pcx"] if arg.get("pcx") is not None else np.zeros(len(arg["E"])))]   # d72
net["pclo"] = float(arg.get("pclo", 0.0)); net["pchi"] = float(arg.get("pchi", 0.0))
for nm in ("cwall", "wm"):
    net[nm] = [int(x) for x in arg[nm]]
net["E"] = [int(x) for x in np.asarray(arg["E"]).ravel()]
for nm in ("ncell", "kglot", "klip", "knos", "jfrom", "kin", "slit", "wrad", "asplp", "branch", "gate", "src", "glim",
           "radkin", "labfc", "disp", "npk", "kleak"):
    net[nm] = int(arg[nm])
for nm in ("jad", "jaq", "jlab", "floor", "bll", "LG0", "rrk", "glo", "wallg", "walld", "gjet", "jtol", "gfall"):
    net[nm] = float(arg[nm])
res["net"] = net
res["F0_Q1"] = float(v2.F0_Q1); res["FOLD_L"] = float(v2.FOLD_L); res["PGAP"] = float(getattr(v2, "PGAP", 0.0))
res["A_ADD"] = float(v2.A_ADD); res["noise_hi"] = float(v2.NOISE_HI); res["raddir"] = float(v2.RADDIR)
json.dump(res, sys.stdout)
'''


def point(v, lar, jaw, fixn=None):
    env = dict(os.environ, PROTO=PROTO, VOWELS=json.dumps(VOWELS), NOTES=json.dumps(NOTES), REF_MIDI=str(REF_MIDI),
               V2_LARYNX=repr(lar), SPEAKER_SINGJAW=repr(jaw), V2_TRACH_N=str(TRACH_N))
    if fixn:
        env["FIXN"] = str(fixn)
    if v != 0.0:
        env["V2_VOICE"] = repr(v)
    else:
        env.pop("V2_VOICE", None)                 # 0 = the default body exactly
    r = subprocess.run([sys.executable, "-c", WORKER], env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("point %r failed:\n%s" % ((v, lar, jaw), r.stderr[-3000:]))
    print("point voice %+.2f larynx %.1f jaw %.1f" % (v, lar, jaw), flush=True)
    return (v, lar, jaw), json.loads(r.stdout)


def main():
    import numpy as np
    out = sys.argv[1]
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 2
    # one count for every voice, so the voice knob glides between networks of the same structure: the default body's
    # own (the median of its vowels' counts at the default larynx / jaw: ~0.4 cm cells as the planner makes them). The
    # largest count (52, the deepest voice, larynx 1.6) made the default's cells 0.35 cm: 4-10 kHz 4-5 dB off its renders
    with ThreadPoolExecutor(jobs) as ex:
        dflt = dict(ex.map(lambda p: point(*p), [(0.0, 0.8, 0.0)]))
    nd = int(np.median(list(dflt[(0.0, 0.8, 0.0)]["ncell_own"].values())))
    fixn = {v: nd for v in VOICES}
    print("cells per voice:", fixn, flush=True)
    pts = [(v, l, j) for v in VOICES for l in LARYNX for j in JAW]
    with ThreadPoolExecutor(jobs) as ex:
        res = dict(ex.map(lambda p: point(*p, fixn=fixn[p[0]]), pts))
    W = []
    w = lambda key, vals: W.append("%s %d %s" % (key, len(vals), " ".join(repr(float(x)) for x in vals)))
    W.append("# Speaker live-preview tables (make_preview_tables.py). grid voice x larynx x jaw x vowel")
    w("voices", VOICES); w("larynx", LARYNX); w("jaw", JAW); w("notes", NOTES)
    W.append("vowels %d %s" % (len(VOWELS), " ".join(n for n, _ in VOWELS)))
    for v in VOICES:   # one network per voice: the one built at the body's default larynx (0.8) and jaw (0)
        r0 = res[(v, 0.8, 0.0)]
        for l in LARYNX:
            for j in JAW:
                assert res[(v, l, j)]["net"]["ncell"] == r0["net"]["ncell"]
                assert res[(v, l, j)]["net"]["fp"] == r0["net"]["fp"], ("the folds change with larynx / jaw", v, l, j)
        W.append("voice %r" % v)
        n = r0["net"]
        # the connections of the default voice for every voice (so the voice knob glides between networks of one
        # structure): with 52 cells the deeper voices' piriform branches attach one cell (~0.3 cm) higher than their
        # own build would put them (2 of 130 edges, measured 12-02); every other connection is the same
        n_ref = res[(0.0, 0.8, 0.0)]["net"]
        E_own, E_ref = np.array(n["E"]).reshape(-1, 3), np.array(n_ref["E"]).reshape(-1, 3)
        dif = np.nonzero((E_own != E_ref).any(1))[0]
        assert len(dif) <= 2 and all(abs(E_own[i] - E_ref[i]).max() <= 1 for i in dif), ("voice", v, dif)
        n = dict(n, E=n_ref["E"])
        for key in ("cwall", "wm", "kglot", "klip", "knos", "ncell"):
            assert n[key] == n_ref[key], ("the network's structure changes with the voice", v, key)
        for key in ("cA", "cl", "cper", "Mw", "Bw", "Kw", "eL", "eR", "kf", "kb", "kbl", "fp", "eaux0", "cwall", "wm", "E", "pcx"):
            w("net." + key, n[key])
        for key in ("ncell", "kglot", "klip", "knos", "jfrom", "kin", "slit", "wrad", "asplp", "branch", "gate", "src",
                    "glim", "radkin", "labfc", "disp", "npk", "kleak", "jad", "jaq", "jlab", "floor", "bll", "LG0", "rrk",
                    "glo", "wallg", "walld", "gjet", "jtol", "gfall", "pclo", "pchi"):
            w("net." + key, [n[key]])
        for key in ("F0_Q1", "FOLD_L", "PGAP", "A_ADD", "noise_hi", "raddir"):
            w(key, [r0[key]])
    for (v, l, j), r in sorted(res.items()):
        for name, _ in VOWELS:
            x = r["vowels"][name]
            W.append("shape %r %r %r %s" % (v, l, j, name))
            w("A", x["A"]); w("Ltot", [x["Ltot"]]); w("vp", [x["vp"]]); w("tth", [x["tth"]]); w("a0", [x["a0"]])
            w("pg", [x["pg"]]); w("cmd", x["cmd"]); w("pl", x["pl"])
    import numpy as np
    from scipy.signal import butter, sosfilt
    sys.path.insert(0, PROTO)
    FS = 176400.0
    nh = res[(0.0, 0.8, 0.0)]["noise_hi"]
    sos = butter(2, [200, nh], "band", fs=FS, output="sos")
    x = sosfilt(sos, np.random.default_rng(23).standard_normal(int(FS * 20)))
    w("noise.sos", sos.ravel()); w("noise.gain", [1.0 / float(x.std())])
    with open(out, "w") as f:
        f.write("\n".join(W) + "\n")
    print("wrote", out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()
