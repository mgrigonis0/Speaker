"""d105 figures, all in fine detail (1/12 octave) and over time, men and women side by side:
  fig_entry.png   how a vowel enters after each kind of sound: median spectrum -150..+200 ms re the vowel entry,
                  each band re its own held level (0 dB = arrived)
  fig_exit.png    how a vowel leaves into each kind of sound (and into a pause): -200..+150 ms re the vowel exit
  fig_cons.png    each consonant between vowels over its span (start to end in 10 steps), re the vowels around it
  fig_vowels.png  each held vowel's spectrum (re its own level) and how it changes from the note's start to its end
  fig_pitch.png   pitch over the held note (vibrato removed) and the vibrato, per singer
    python3 -I d105_figs.py"""
import glob as _glob, os, pathlib, sys, pickle
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
try:
    _helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-figure-style/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
    exec(pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found").read_text(encoding="utf-8"))
except OSError:
    print("figure helpers not loaded")
    apply_figure_style = lambda **k: None
    render_check = lambda *a, **k: dict.fromkeys(("overlaps", "outside", "cut", "small", "on_data"), ())
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d105_analyse import F12, HOP, CLS, VOW
HERE = os.path.dirname(os.path.abspath(__file__)); D = '/home/claude/data/d105/'
E = pickle.load(open(D + 'events.pkl', 'rb')); V = [e for e in E if 'vowel' in e]; C = [e for e in E if 'cons' in e]
apply_figure_style(sizes=(10, 9, 8))
YT = [np.argmin(np.abs(F12 - f)) for f in (100, 200, 500, 1000, 2000, 5000, 10000)]; YL = ['100', '200', '500', '1k', '2k', '5k', '10k']


def cls_of(p): return 'vowel' if p in VOW else ('pause' if p == '#' else CLS.get(p, '?'))


def singer_median(evs, key):
    """median per singer, then median across singers (each singer counts once)"""
    per = {}
    for e in evs: per.setdefault(e['singer'], []).append(e[key].astype(float))
    m = [np.median(v, 0) for v in per.values() if len(v) >= 3]
    return (np.median(m, 0), len(m), sum(len(v) for v in per.values() if len(v) >= 3)) if m else (None, 0, 0)


def grid(rows, cols, fn, ttl):
    fig, ax = plt.subplots(len(rows), len(cols), figsize=(13.33, 2.1 * len(rows) + 0.8), sharex=True, sharey=True, constrained_layout=True, squeeze=False)
    im = None
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            a = ax[i, j]; M, ns, n, ext = fn(r, c)
            if M is None: a.set_axis_off(); continue
            im = a.imshow(np.clip(M, -40, 10).T, aspect='auto', origin='lower', extent=ext, cmap='magma', vmin=-40, vmax=10, interpolation='nearest')
            a.set_title('%s, %s (%d singers, %d)' % (c, r, ns, n), fontsize=8); a.set_yticks(np.array(YT) + 0.5); a.set_yticklabels(YL)
            a.axvline(0, color='c', lw=0.6)
    fig.colorbar(im, ax=ax, label='dB re the held vowel, band by band', shrink=0.6)
    fig.suptitle(ttl, x=0.01, ha='left'); return fig


def save(fig, name):
    out = os.path.join(HERE, name); fig.savefig(out); r = render_check(fig, final_width_in=13.33, min_pt=8); plt.close(fig)
    print(out, {k: v for k, v in r.items() if v})


ENT = ['pause', 'stop-', 'stop+', 'fric-', 'fric+', 'affr', 'nasal', 'liquid', 'glide', 'h']
f = lambda g, pc: (lambda r: (r[0], r[1], r[2], [-150, 200, 0, len(F12)]))(singer_median([e for e in V if e['g'] == g and 'entry' in e and cls_of(e['prev']) == pc and e['dur'] > 0.25], 'entry'))
save(grid(['man', 'woman'], ENT[:5], f, 'Vowel entry after each kind of sound: ms re the entry (0), 1/12 octave, each band re its held level'), 'fig_entry_a.png')
save(grid(['man', 'woman'], ENT[5:], f, 'Vowel entry after each kind of sound (continued)'), 'fig_entry_b.png')
f = lambda g, nc: (lambda r: (r[0], r[1], r[2], [-200, 150, 0, len(F12)]))(singer_median([e for e in V if e['g'] == g and 'exit' in e and cls_of(e['next']) == nc and e['dur'] > 0.25], 'exit'))
save(grid(['man', 'woman'], ENT[:5], f, 'Vowel exit into each kind of sound (pause = the note ends): ms re the exit (0)'), 'fig_exit_a.png')
save(grid(['man', 'woman'], ENT[5:9], f, 'Vowel exit into each kind of sound (continued)'), 'fig_exit_b.png')
CON = [c for c in ['P', 'T', 'K', 'B', 'D', 'G', 'CH', 'JH', 'F', 'TH', 'S', 'SH', 'V', 'DH', 'Z', 'M', 'N', 'NG', 'L', 'R', 'W', 'Y', 'HH']
       if sum(e['cons'] == [c] for e in C) >= 15]
for k in range(0, len(CON), 6):
    f = lambda g, c: (lambda r: (r[0], r[1], r[2], [0, 100, 0, len(F12)]))(singer_median([e for e in C if e['g'] == g and e['cons'] == [c]], 'span'))
    save(grid(['man', 'woman'], CON[k:k + 6], f, 'Consonants between vowels, start to end of the consonant (%), re the two vowels'), 'fig_cons_%d.png' % (k // 6))
# vowels: shape re own level, man vs woman, and the change end - start
VW = [v for v in ['IY', 'IH', 'EY', 'EH', 'AE', 'AH', 'AA', 'AO', 'OW', 'UH', 'UW', 'ER', 'AY', 'AW'] if sum(e.get('vowel') == v and 'held' in e for e in V) >= 20]
fig, ax = plt.subplots(int(np.ceil(len(VW) / 4)), 4, figsize=(13.33, 2.3 * int(np.ceil(len(VW) / 4)) + 0.6), sharex=True, sharey=True, constrained_layout=True, squeeze=False)
for k, v in enumerate(VW):
    a = ax.flat[k]
    for g, col in (('man', 'C0'), ('woman', 'C3')):
        ev_ = [e for e in V if e['g'] == g and e['vowel'] == v and 'env' in e]
        per = {}
        for e in ev_: per.setdefault(e['singer'], []).append(e['env'].astype(float))
        mids = [np.nanmedian([x[2] for x in L], 0) for L in per.values() if len(L) >= 3]
        ends = [np.nanmedian([x[4] for x in L], 0) for L in per.values() if len(L) >= 3]
        if not mids: continue
        M = np.nanmedian(mids, 0); Me = np.nanmedian(ends, 0)
        if len(mids) >= 3: a.fill_between(np.log2(F12), np.nanpercentile(mids, 25, 0), np.nanpercentile(mids, 75, 0), color=col, alpha=0.15, lw=0)
        a.plot(np.log2(F12), M, color=col, lw=1, label='%s (%d singers, %d)' % (g, len(mids), sum(len(L) for L in per.values() if len(L) >= 3)))
        a.plot(np.log2(F12), Me, color=col, lw=0.8, ls=':')
    a.set_title(v); a.legend(fontsize=8, loc='upper right', frameon=False); a.set_xticks(np.log2([100, 300, 1000, 3000, 10000])); a.set_xticklabels(['100', '300', '1k', '3k', '10k'])
    a.set_ylim(-50, 5)
for a in ax.flat[len(VW):]: a.set_axis_off()
fig.supxlabel('Hz'); fig.supylabel('partial levels, dB re the strongest partial')
fig.suptitle('Held vowels, resonance envelope from the partials: note middle (solid, shade = middle half of singers), note end (dotted)', x=0.01, ha='left'); save(fig, 'fig_vowels.png')
# pitch over the note
fig, ax = plt.subplots(1, 2, figsize=(13.33, 4), constrained_layout=True, sharey=True)
for a, g in zip(ax, ('man', 'woman')):
    tr = [e for e in V if e['g'] == g and e.get('f0_trend') is not None and e['dur'] > 0.6]
    for e in tr[:400]:
        t = np.arange(len(e['f0_trend'])) * 4 * HOP; a.plot(t, e['f0_trend'].astype(float), color='0.6', lw=0.3, alpha=0.4)
    a.set_title('%s: pitch over held notes, vibrato removed (%d notes, %d singers)' % (g, len(tr), len({e['singer'] for e in tr})))
    a.set_xlabel('s from the vowel entry'); a.set_ylim(-250, 250); a.set_xlim(0, 2.5)
ax[0].set_ylabel('cents re the note middle'); save(fig, 'fig_pitch.png')
