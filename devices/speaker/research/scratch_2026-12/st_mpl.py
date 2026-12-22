import sys, os
sys.path.insert(0, os.getcwd())
import polygon
from matplotlib.path import Path
calls = [0]
def mpl(poly, pts):
    calls[0] += 1
    return Path(poly).contains_points(pts)
polygon.contains_points = mpl
sys.argv = ['render_job.py', '--selftest', '/tmp/st_mpl.wav']
import runpy
try: runpy.run_path('render_job.py', run_name='__main__')
except SystemExit: pass
print('matplotlib calls', calls[0], file=sys.stderr)
