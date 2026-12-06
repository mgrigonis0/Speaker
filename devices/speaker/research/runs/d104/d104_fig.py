"""d104 figure: real | ours (aligned onto real time) | ours - real, 1/12 octave every 5 ms, sounds marked.
    python3 -I d104_fig.py NAME [T0 T1]"""
import glob as _glob, os, pathlib, sys, json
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
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
name = sys.argv[1]; D = np.load(os.path.join(HERE, name + '.npz'), allow_pickle=True)
Lr, Lo, F, hop = D['Lr'], D['Lo'], D['F12'], float(D['hop']); segs = json.loads(str(D['segs']))
T = np.arange(len(Lr)) * hop
t0, t1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, T[-1])
apply_figure_style(sizes=(10, 9, 8))
fig, ax = plt.subplots(3, 1, figsize=(13.33, 7.5), sharex=True, constrained_layout=True)
ext = [T[0], T[-1], 0, len(F)]
yt = [np.argmin(np.abs(F - f)) for f in (100, 200, 500, 1000, 2000, 5000, 10000)]
for a, L, ttl in ((ax[0], Lr, 'Real singer'), (ax[1], Lo, 'Ours, same words, pitch line and timing (aligned onto real time)')):
    im = a.imshow(np.clip(L, -70, 0).T, aspect='auto', origin='lower', extent=ext, cmap='magma', vmin=-70, vmax=0, interpolation='nearest')
    a.set_title(ttl); a.set_ylabel('Hz')
fig.colorbar(im, ax=ax[:2], label='dB re phrase level', pad=0.01)
d = np.clip(Lo - Lr, -20, 20); d = np.where((Lr < -60) & (Lo < -60), np.nan, d)
im2 = ax[2].imshow(d.T, aspect='auto', origin='lower', extent=ext, cmap='RdBu_r', vmin=-20, vmax=20, interpolation='nearest')
fig.colorbar(im2, ax=ax[2], label='ours - real, dB', pad=0.01)
ax[2].set_title('Difference: red = ours stronger, blue = ours weaker'); ax[2].set_ylabel('Hz'); ax[2].set_xlabel('time in the real phrase (s)')
for a in ax:
    a.set_yticks(np.array(yt) + 0.5); a.set_yticklabels(['100', '200', '500', '1k', '2k', '5k', '10k'])
    for s0, s1, lab in segs:
        if t0 <= s0 <= t1: a.axvline(s0, color='w' if a is not ax[2] else 'k', lw=0.4, alpha=0.6)
for s0, s1, lab in segs:
    if t0 <= (s0 + s1) / 2 <= t1:
        ax[0].text((s0 + s1) / 2, len(F) + 1, lab, ha='center', va='bottom', fontsize=8, clip_on=False)
ax[0].set_title('Real singer', pad=16)
ax[2].set_xlim(t0, t1)
out = os.path.join(HERE, name + ('_fig.png' if len(sys.argv) <= 3 else '_fig_%g.png' % t0))
fig.savefig(out); print(out, render_check(fig, final_width_in=13.33, min_pt=8))
