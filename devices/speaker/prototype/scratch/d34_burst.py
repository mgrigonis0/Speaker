import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, line_probe as LP, d33_burst as DB
W = ['coat', 'take', 'time', 'pie', 'two', 'kiss', 'go', 'day', 'buy']
out = {}
for w in W:
    y, fs, art = LP.render_ours(w, [(50, 0.8)]); x = np.nan_to_num(np.asarray(y, float)); ev = art['events']
    for i, e in enumerate(ev):
        if e[0] == 'stop' and i + 1 < len(ev) and e[1].lower() in 'ptkbdg':
            r = DB.meas(x, int(fs), e[2], e[3], e[3] + 0.05, ev[i + 1][3] if ev[i + 1][3] > ev[i + 1][2] + 0.1 else ev[i + 1][2] + 0.3)
            if r: out.setdefault(e[1].lower(), []).append(r[0])
print(os.environ.get('TAG', ''), ' '.join('%s %+.0f' % (k, np.median(v)) for k, v in sorted(out.items())), flush=True)
