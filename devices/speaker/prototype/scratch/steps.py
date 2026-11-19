import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, v2, d9_cycles as D, d14_line_f0 as L
text,notes=LN.LINES['row']
ug,f0,cmd,art=L.render(text,notes,True)
t,f=D.cycles(ug); st=12*np.log2(f/130.81)   # re C3 (midi 48)
tn=np.cumsum([0]+[d for m,d in art['notes']])
mids=[m for m,d in art['notes']]
for k in range(1,len(mids)):
    if mids[k]!=mids[k-1]:
        b=tn[k]; s=(t>b-0.15)&(t<b+0.25); a0=mids[k-1]-48; a1=mids[k]-48
        tt=t[s]-b; ss=st[s]
        # 10-90 % crossing times
        lo=a0+0.1*(a1-a0); hi=a0+0.9*(a1-a0)
        sgn=np.sign(a1-a0)
        def cross(v):
            i=np.where(sgn*(ss-v)>=0)[0]; return tt[i[0]] if len(i) else np.nan
        print('note %d->%d (%+d st) at %.2f s: 10-90%% from %+.0f to %+.0f ms = %.0f ms | human max speed (Xu & Sun 2002) %.0f ms'%(mids[k-1],mids[k],a1-a0,b,1000*cross(lo),1000*cross(hi),1000*(cross(hi)-cross(lo)),89.6+8.7*abs(a1-a0)))
