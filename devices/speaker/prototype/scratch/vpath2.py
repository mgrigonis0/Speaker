import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, lyrics as LY, score as SC, v2, nose_tf as NT
sy=LY.parse(*LN.LINES['row']); art=SC.build(sy,v2.CPS); A=np.array(art['aopen']); Ls=np.asarray(art['lens']); vp=np.asarray(art['vp'])
ev=sorted([(a,b,p) for k,p,a,b,*_ in art['events']])
def path(a,b):
    out=[]
    for q in (0.1,0.25,0.5,0.75,0.9):
        i=int((a+q*(b-a))*v2.CPS); H=NT.solve(np.maximum(A[i],v2.FLOOR),Ls[i],vp[i],NT.nose_default())[0]; pk=NT.peaks(H,150,4000)[0]; out.append('%d/%d'%(pk[0],pk[1]))
    return out
r=[e for e in ev if e[2]=='r']; b=[e for e in ev if e[2]=='b'][0]; t=[e for e in ev if e[2]=='t' and e[0]>b[1]][0]
d=[e for e in ev if e[2]=='d' and e[0]>4.8][0]; n=[e for e in ev if e[2]=='n' and e[0]>d[1]][0]
print(sys.argv[1],'row#2', path(r[1][1], r[2][0]-0.05)); print(sys.argv[1],'boat', path(b[1],t[0])); print(sys.argv[1],'down', path(d[1],n[0]))
