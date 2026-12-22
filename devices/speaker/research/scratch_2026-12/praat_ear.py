import sys, os, runpy
sys.path.insert(0, os.getcwd())
import numpy as np, pitch_ac, parselmouth
def tp(x, sr, ts, lo, hi):
    p = parselmouth.Sound(np.asarray(x, float), sr).to_pitch(time_step=ts, pitch_floor=lo, pitch_ceiling=hi)
    return p.xs(), p.selected_array['frequency']
pitch_ac.to_pitch = tp
sys.argv = ['render_job.py'] + sys.argv[1:]
try: runpy.run_path('render_job.py', run_name='__main__')
except SystemExit: pass
