import glob as _glob, os, pathlib, pickle
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
try:
    _helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-figure-style/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
    exec(pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found").read_text(encoding="utf-8"))
except OSError:
    print("figure helpers not loaded")
    apply_figure_style = lambda **k: None
    set_frame = panel_letter = goodness_arrow = lambda *a, **k: None
    panel_crops = lambda *a, **k: {}
    render_check = lambda *a, **k: dict.fromkeys(("overlaps", "outside", "cut", "small", "on_data"), ())
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
apply_figure_style()
D = pickle.load(open("ltas.pkl", "rb")); B = D["bands"]; O = D["out"]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True); fig.subplots_adjust(wspace=0.25)
for ax, sex, name, L in zip(axs, ("male", "female"), ("Men", "Women"), "ab"):
    R = np.array([x[1] for x in O[("real", sex)]]); U = np.array([x[1] for x in O[("ours", sex)]])
    ax.fill_between(B, np.percentile(R, 25, 0), np.percentile(R, 75, 0), color="0.82", lw=0)
    ax.plot(B, np.median(R, 0), color="0.25", lw=1.2); ax.plot(B, np.median(U, 0), color="#c2410c", lw=1.6)
    cr = np.median([x[2] for x in O[("real", sex)]]); co = np.median([x[2] for x in O[("ours", sex)]])
    ax.set_xscale("log"); ax.set_xticks([125, 250, 500, 1000, 2000, 4000, 8000]); ax.set_xticklabels(["125", "250", "500", "1k", "2k", "4k", "8k"])
    ax.set_xlabel("Frequency (Hz)"); ax.set_title("%s: vowel resonance contrast\nreal %.1f dB, ours %.1f dB" % (name, cr, co))
    if sex == "male":
        ax.text(150, -38, "real singers (median, IQR)", color="0.25", fontsize=8); ax.text(150, -44, "ours", color="#c2410c", fontsize=8)
    panel_letter(ax, L); ax.margins(x=0.02)
axs[0].set_ylabel("Level re 0.1-5 kHz (dB)")
fig.savefig("fig_ltas.png")
found = render_check(fig, final_width_in=7.2, min_pt=7); f = {k: v for k, v in found.items() if v}
from PIL import Image; dpi = round(Image.open("fig_ltas.png").info.get("dpi", (0,))[0], 1) or 400
print("layout check: %.2f in wide;" % (Image.open("fig_ltas.png").size[0] / dpi), f if f else "nothing found")
im = Image.open("fig_ltas.png"); w = 720; im.resize((w, round(im.height * w / im.width))).save("/tmp/whole.png")
