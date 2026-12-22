import os, sys, json, time, numpy as np
sys.path.insert(0, os.getcwd())
import cfg, v2, voice
out = {}
for text in ("ah", "who", "he", "may"):
    t = time.time()
    y, sr, art, M = voice.sing(text, [(50, 1.6)])
    out[text] = np.asarray(y, float).tolist()
print(json.dumps({'cells': len(v2.arrays(v2.build(46, np.full(46, 3.0), 17.0)[0])[0])}))
np.save(sys.argv[1], np.array([np.pad(np.asarray(out[k]), (0, 200000))[:150000] for k in out]))
