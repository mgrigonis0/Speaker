import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, v2, d9_cycles as D, d14_line_f0 as L
v2.TRACE=1
ug,f0,cmd,art,y=L.render(*LN.LINES[sys.argv[1]], ear=(sys.argv[4]=="on"))
tr=np.asarray(v2.LAST_TRACE); 
a0,a1=float(sys.argv[2]),float(sys.argv[3])
# glottal area per sample is not returned by render; recompute via synth? use ug minima instead
t,f=D.cycles(ug); A=np.array(art['aopen']); add=np.asarray(art['addu']); vp=np.asarray(art['vp'])
for tt,ff in zip(t,f):
    if a0<tt<a1:
        i0=int((tt-1/ff)*v2.FS); i1=int(tt*v2.FS); fr=int(tt*v2.CPS)
        print('%.3f s F0 %5.0f Hz  flow min %5.0f max %5.0f  addu %.2f  oral min area %.3f  P behind constriction %5.1f cmH2O  velum %.2f'%(tt,ff,ug[i0:i1].min(),ug[i0:i1].max(),add[fr],A[fr,int(0.3*A.shape[1]):].min(),tr[i0:i1,4].mean()/v2.CMH2O,vp[fr]))
