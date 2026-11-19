import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, lyrics as LY, score as SC, v2, nose_tf as NT
for ln,a,b in (('row',3.78,3.95),('moon',1.99,2.06)):
    sy=LY.parse(*LN.LINES[ln]); art=SC.build(sy,v2.CPS); A=np.array(art['aopen']); Ls=np.asarray(art['lens']); ad=np.asarray(art['addu'])
    print(ln, ' '.join('%.2f:%.2f/%.2f'%(t,A[int(t*v2.CPS),int(0.3*A.shape[1]):].min(),ad[int(t*v2.CPS)]) for t in np.arange(a,b,0.01)))
