import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, d14_line_f0 as L, d9_cycles as D, v2
text,notes=LN.LINES['moon']
ug,f0,cmd,art,y=L.render(text,notes,ear=True)
t,f=D.cycles(ug); tgt=np.interp(t,np.arange(len(f0))/v2.CPS,f0); st=12*np.log2(f/tgt)
ev=sorted([(a,b,p) for k,p,a,b,*_ in art['events']])
amp=[]
for i in range(len(t)):
    i0=int((t[i]-1/f[i])*v2.FS); i1=int(t[i]*v2.FS); amp.append(ug[i0:i1].max()-ug[i0:i1].min())
amp=np.array(amp); da=20*np.log10(amp[1:]/np.maximum(amp[:-1],1e-3))
d=np.diff(st)
print('cycles',len(t),'| steps >0.5 st:',int((abs(d)>0.5).sum()),'| >1 st:',int((abs(d)>1).sum()),'| flow-amplitude steps >3 dB:',int((abs(da)>3).sum()))
for i in np.where((abs(d)>0.5)|(abs(da)>3))[0]:
    ph=[p for a,b,p in ev if a-0.03<=t[i]<b+0.03]
    print('%.3f  F0 %+.1f -> %+.1f st  amp %+.1f dB  near %s'%(t[i],st[i],st[i+1],da[i],ph))
