import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, d14_line_f0 as L, d9_cycles as D, v2
v2.TRACE=1
text,notes=LN.LINES['row']
if len(sys.argv)>1: text=text.replace('your','your[Y AO1]')
ug,f0,cmd,art,y=L.render(text,notes, ear=True)
t,f=D.cycles(ug); d=np.diff(ug)*v2.FS
tr=np.asarray(v2.LAST_TRACE)
for tt,ff in zip(t,f):
    if 3.0<tt<3.45:
        i0=int((tt-1/ff)*v2.FS); i1=int(tt*v2.FS)
        print('%.3f F0 %4.0f  flow peak %4.0f min %4.0f  MFDR %7.0f  Poral %5.1f cmH2O'%(tt,ff,ug[i0:i1].max(),ug[i0:i1].min(),-d[i0:i1].min()/1000,tr[i0:i1,4].mean()/v2.CMH2O))
