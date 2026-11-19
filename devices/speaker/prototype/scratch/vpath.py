import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, lyrics as LY, score as SC, v2, nose_tf as NT, line_probe as LP
sy=LY.parse(*LN.LINES['row']); art=SC.build(sy,v2.CPS); A=np.array(art['aopen']); Ls=np.asarray(art['lens']); vp=np.asarray(art['vp'])
ev=sorted([(a,b,p) for k,p,a,b,*_ in art['events']])
def path(a,b):
    out=[]
    for q in (0.1,0.25,0.5,0.75,0.9):
        i=int((a+q*(b-a))*v2.CPS); H=NT.solve(np.maximum(A[i],v2.FLOOR),Ls[i],vp[i],NT.nose_default())[0]; pk=NT.peaks(H,150,4000)[0]; out.append((pk[0],pk[1]))
    return out
# boat: vowel between B end and T start; down: between D end and N start
B_=[e for e in ev if e[2]=='b'][0]; T_=[e for e in ev if e[2]=='t' and e[0]>B_[1]][0]
D_=[e for e in ev if e[2]=='d' and e[0]>4.8][0]; N_=[e for e in ev if e[2]=='n' and e[0]>D_[1]][0]
for nm,(a,b) in (('boat ow',(B_[1],T_[0])),('down aw',(D_[1],N_[0]))):
    p=path(a,b); print(sys.argv[1],nm,'F1',[x[0] for x in p],'F2',[x[1] for x in p])
