import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, lyrics as LY, score as SC, v2, nose_tf as NT
text,notes=LN.LINES['row']
if sys.argv[1]=='nor': text=text.replace('your','your[Y AO1]')
sy=LY.parse(text,notes); art=SC.build(sy,v2.CPS); A=np.array(art['aopen']); Ls=np.asarray(art['lens']); vp=np.asarray(art['vp'])
print(sys.argv[1], ' '.join('%.2f:%d/%d/%d'%((t,)+tuple(NT.peaks(NT.solve(np.maximum(A[int(t*v2.CPS)],v2.FLOOR),Ls[int(t*v2.CPS)],vp[int(t*v2.CPS)],NT.nose_default())[0],150,4000)[0][:3])) for t in np.arange(3.16,3.42,0.03)))
