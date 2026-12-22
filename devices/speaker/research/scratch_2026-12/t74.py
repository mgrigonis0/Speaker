import sys, numpy as np
sys.path.insert(0,'.')
import v2, score as SC, lyrics as LY
txt='me and you see the moon'; notes=[(50,.5),(55,.5),(60,.6),(64,.6),(62,.4),(67,.8)]
a=SC.build(LY.parse(txt,notes), v2.CPS); print(a.get('opening') if 'opening' in a else None)
x=np.asarray(a['aopen']); print(x.shape, float(np.abs(x).sum()))
