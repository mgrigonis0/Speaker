#!/usr/bin/env python3
"""The head accent's data for the device panel (2026-12-02): per vowel (ah eh ee oo, held at the defaults), the model's
own midsagittal outlines (the MRI back wall / palate, the tongue contour, the incisor, the lip opening) and the
Ruthven subject-4 scan's outlines of the frame nearest that tongue (head profile above the scan's cut, jaw with lower
lip and floor, soft palate, teeth, the tongue's underside). The panel (speaker.panel.js) builds the picture from these
as design/tract3d.py does (mockup 05), moving them with the knobs.
    python3 make_head_data.py OUT.json"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.join(HERE, "..", "..", "prototype")
DESIGN = os.path.join(HERE, "..", "..", "design")
sys.path.insert(0, PROTO); sys.path.insert(0, DESIGN)
os.chdir(PROTO)
import cfg  # noqa: F401,E402
import g_tract as GTR  # noqa: E402
import score as SC  # noqa: E402
import voice  # noqa: E402
import tract3d as T  # noqa: E402

M = json.load(open(os.path.join(DESIGN, "mri_s4_outlines.json")))["frames"]
out = {"source": "model outlines (g_tract) + Ruthven et al. 2023 subject 4 (CC BY 4.0)", "vowels": {}}
for name, tok in (("ah", "ah[AA1]"), ("eh", "eh[EH1]"), ("ee", "ee[IY1]"), ("oo", "oo[UW1]")):
    P = voice.plan(tok, [(50, 0.8)])
    x = P["x"]; i = len(x) // 2
    tg = SC.targets(); A, R = tg["A"], tg["R"]
    fr = dict(outer=GTR.outer_wall(A).tolist(), inner=GTR.inner_wall(x[i][:7], R).tolist(),
              incisor=[float(v) for v in A["incisor"]], lip_h=float(x[i][7]))
    k = T.pick_frame(fr, M); m = M[k]
    arc = T._arc_above([tuple(p) for p in m["head"]], 1.2)
    low = T._lower_run([tuple(p) for p in m["tongue"]], m["tongue_air"])
    def r(pts, n=None):
        """round, and thin to n points spaced evenly along the outline (the panel extrudes every segment)"""
        p = np.asarray(pts, float)
        if n and len(p) > n:
            s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
            t = np.linspace(0, s_[-1], n)
            p = np.c_[np.interp(t, s_, p[:, 0]), np.interp(t, s_, p[:, 1])]
        return [[round(float(a), 3), round(float(b), 3)] for a, b in p]
    out["vowels"][name] = dict(outer=r(fr["outer"], 60), inner=r(fr["inner"], 60), incisor=fr["incisor"], lip_h=round(fr["lip_h"], 3),
                               frame=k, head=r(arc, 90), jaw=r([p for p in m["jaw"] if p[1] > 0.1], 40), velum=r(m["velum"], 20),
                               teeth=r(m["teeth"], 12), tongue_low=r(low, 30), tongue_ybot=round(min(p[1] for p in m["tongue"]) + 0.15, 3))
    print(name, "frame", k, "head", len(arc), "jaw", len(out["vowels"][name]["jaw"]), flush=True)
json.dump(out, open(sys.argv[1], "w"), separators=(",", ":"))
print("wrote", sys.argv[1], os.path.getsize(sys.argv[1]) // 1024, "KB")
