import sys, os, runpy
sys.path.insert(0, os.getcwd())
bad = ("parselmouth","matplotlib","pandas","openpyxl","cmudict")
class F:
    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in bad: raise ImportError("blocked " + name)
        return None
sys.meta_path.insert(0, F())
script = sys.argv[1]; sys.argv = sys.argv[1:]
runpy.run_path(script, run_name="__main__")
