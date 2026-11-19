import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, lyrics as LY, score as SC, v2
text,notes=LN.LINES['moon']
if len(sys.argv)>2: text=text.replace('cold',sys.argv[2])
art=SC.build(LY.parse(text,notes),v2.CPS); A=np.array(art['aopen']); n=A.shape[1]
ev=[(a,b) for kk,p,a,b,*_ in art['events'] if p=='k'][0]
i=int((ev[1]-0.02)*v2.CPS)
print('%-14s cells %d..%d at k-20ms: %s'%(sys.argv[1],24,n-1,' '.join('%.2f'%x for x in A[i,24:])))
