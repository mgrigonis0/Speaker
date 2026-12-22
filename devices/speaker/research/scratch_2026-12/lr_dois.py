import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
for q in ["Saitou Goto 2009 Acoustic and perceptual effects of vocal training in amateur male singing Interspeech",
          "Maher Beauchamp 1990 An investigation of vocal vibrato for synthesis Applied Acoustics",
          "Yamasaki 2017 Perturbation measurements on the degree of naturalness of synthesized vowels Journal of Voice",
          "Szekely Henter Beskow Gustafson 2020 Breathing and speech planning in spontaneous speech synthesis",
          "Schotanus The effect of timing on the singer's tone of voice",
          "Toda Tokuda 2007 A speech parameter generation algorithm considering global variance for HMM-based speech synthesis"]:
    r = crossref_lookup(q); print(q[:50], '->', r and (r['doi'], r['title'][:70], r['year'], r['authors'][:2]))
print(style_pass(open('/home/claude/speaker/devices/speaker/research/runs/lr1/research.md').read()))
r = verify_dois(['10.21437/interspeech.2009-65','10.1016/0003-682x(90)90045-v'])
print({k:(v['ok'], v.get('title','')[:50], v.get('retracted')) for k,v in r.items()})
