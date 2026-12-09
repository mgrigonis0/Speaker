"""lr7: the folds own cycle rate through the zh of gently (glottal area crossings), run from prototype/ with V2_BODY=female."""
import sys, os, numpy as np, pickle; sys.path.insert(0, '.'); import cfg, v2, voice
orig = v2.synth; keep = {}
def wrap(*a, **k):
    y, ug, ag = orig(*a, **k); keep['ag'] = np.asarray(ag); keep['ug'] = np.asarray(ug); return y, ug, ag
v2.synth = wrap
TEXT = 'row row row your boat gently down the stream'
MEL = [(0,3),(0,3),(0,2),(2,1),(4,3),(4,2),(2,1),(4,2),(5,1),(7,6)]
y, sr, art, M = voice.sing(TEXT, [(55.0 + p, 0.25 * d) for p, d in MEL])
ag = keep['ag']; fs = len(ag) / (len(y) / sr)
zh = [x for x in M['ev'] if x[1] == 'ZH'][0]
a0, a1 = int((zh[2] - 0.03) * fs), int((zh[3] + 0.04) * fs); g = ag[a0:a1]
# glottal closures: area crossings of its local midpoint, downward; periods between them
from scipy.ndimage import uniform_filter1d
mid = uniform_filter1d(g, int(fs / 150)); s = np.where((g[:-1] > mid[:-1]) & (g[1:] <= mid[1:]))[0]
per = np.diff(s) / fs; tt = zh[2] - 0.03 + s[1:] / fs
print(os.environ.get('TAG'), 'fs %.0f' % fs, ' '.join('%.3f:%.0f' % (t_, 1 / p) for t_, p in zip(tt, per) if p > 0.0015))
print('area min/max in zh (cm2): %.4f %.4f' % (g.min(), g.max()))
