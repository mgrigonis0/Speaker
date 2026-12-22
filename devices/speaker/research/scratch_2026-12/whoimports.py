import sys, builtins, traceback, os
WATCH = ("parselmouth", "matplotlib", "pandas", "openpyxl", "cmudict")
seen = {}
orig = builtins.__import__
def imp(name, globals=None, locals=None, fromlist=(), level=0):
    top = name.split(".")[0]
    if top in WATCH:
        caller = (globals or {}).get("__file__", "?")
        if caller and "site-packages" not in caller:
            seen.setdefault(top, set()).add(os.path.basename(caller))
    return orig(name, globals, locals, fromlist, level)
builtins.__import__ = imp
sys.argv = ["render_job.py"] + sys.argv[1:]
sys.path.insert(0, os.getcwd())
import runpy
try:
    runpy.run_path("render_job.py", run_name="__main__")
except SystemExit:
    pass
print("IMPORTERS", {k: sorted(v) for k, v in seen.items()})
