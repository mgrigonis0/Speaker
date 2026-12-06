"""d103: the figure: held-vowel harmonic envelopes (man, woman) and the 1-4 kHz level through consonant -> vowel and
vowel -> consonant, ours against the real singers.   python3 -I d103_fig.py -> fig_timbre.png"""
import glob as _glob, os, pathlib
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
matplotlib.use('Agg')
import matplotlib.pyplot as plt
apply_figure_style(sizes=(9, 8, 7))
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
R = np.load('fine_real.npz'); O = np.load('fine_ours.npz'); F6 = R['F6']
OURS, REAL, REAL2 = '#1f5fa8', '#555555', '#aaaaaa'
fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.4)); (a, b), (c, d) = axs
for ax, who, reals, ttl in ((a, 'man', ['man_1M', 'man_2M', 'man_album'], 'His top partials are weak'),
                            (b, 'woman', ['woman_4F'], 'Hers are strong at 1-2.5 kHz')):
    for r in reals:
        y = R[r + '__harm']; ax.plot(F6, y, color=REAL2, lw=0.9)
    y = O[who + '__harm']; ax.plot(F6, y, color=OURS, lw=1.8)
    ax.set_xscale('log'); ax.set_xlim(84, 11500); ax.set_ylim(-80, 2)
    ax.set_xticks([100, 300, 1000, 3000, 10000]); ax.set_xticklabels(['100', '300', '1k', '3k', '10k'])
    ax.set_xlabel('Frequency (Hz)'); ax.set_ylabel('Partial level (dB re voiced total)'); ax.set_title(ttl, loc='left')
    ax.text(0.97, 0.95, 'ours', color=OURS, transform=ax.transAxes, ha='right', va='top')
    ax.text(0.97, 0.86, 'real %s (n=%d)' % ('men' if who == 'man' else 'woman', len(reals)), color=REAL, transform=ax.transAxes, ha='right', va='top')
m = (F6 >= 1000) & (F6 < 4000)
for ax, kind, T, ttl, xl in ((c, 'on', R['TON'], 'Our vowels arrive late', 'Time from voicing onset (ms)'),
                             (d, 'off', R['TOFF'], 'Ours drop deeper', 'Time from voicing offset (ms)')):
    for who, reals, ls in (('man', ['man_1M', 'man_2M', 'man_album'], '-'), ('woman', ['woman_4F'], '--')):
        rm = np.median([R[r + '__' + kind][:, m].mean(1) for r in reals], 0)
        ax.plot(T * 10, rm, color=REAL, lw=1.0, ls=ls); ax.plot(T * 10, O[who + '__' + kind][:, m].mean(1), color=OURS, lw=1.8, ls=ls)
    ax.axvline(0, color='#cccccc', lw=0.8, zorder=0); ax.set_ylim(-48, 8); ax.margins(x=0.03)
    ax.set_xlabel(xl); ax.set_ylabel('1-4 kHz (dB re held vowel)'); ax.set_title(ttl, loc='left')
c.text(0.97, 0.08, 'solid man, dashed woman\nblue ours, grey real', transform=c.transAxes, ha='right', va='bottom', fontsize=7, color=REAL)
for ax, l in zip((a, b, c, d), 'abcd'): panel_letter(ax, l)
fig.tight_layout(); fig.savefig('fig_timbre.png')
found = render_check(fig, final_width_in=7.2, min_pt=7); findings = {k: v for k, v in found.items() if v}
from PIL import Image
im = Image.open('fig_timbre.png'); dpi = round(im.info.get('dpi', (0,))[0], 1) or 400
print('layout check: %.2f in wide; %s' % (im.size[0] / dpi, findings if findings else 'nothing found'))
im.resize((720, round(im.height * 720 / im.width))).save('/tmp/whole.png')
