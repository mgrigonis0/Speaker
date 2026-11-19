# scratch probes (d14-d27, 2026-11-17..19)
One-off probe scripts kept from /tmp so nothing from the session is lost. Run from `prototype/` with
`python3 scratch/NAME.py` after `sys.path` points at `prototype/` (most insert '.'), under a switch set, e.g.
`env $(cat ../sets/I.env) python3 scratch/kzoom.py`. The ones worth keeping were promoted to named tools (see
research/SESSION_2026-11-18_19.md §6): rl.py -> render_lines.py, newline.py -> render_coat.py, newline2.py ->
render_hand.py, flev.py -> word_feats.py, hlev.py -> h_level.py, kglot.py -> d24_kglot.py, kspec.py -> d24_kspec.py,
homehone.py -> d27_homehone.py, tilt.py -> d27_tilt.py, hflow.py -> d27_hflow.py. Others: kzoom.py (k release zoom plot,
d24), stopviz.py (stop spectrograms, d24), ticks.py (lone-click counter, d25), liploop.py (DVTD lip boundary loops, d27 —
not the aperture; use g_dvtd.py), leap/jumps/andthe/vpath/glide/... (d14-d23 pitch-leap, vowel-path and glide probes).
