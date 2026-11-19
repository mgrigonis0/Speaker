import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, d14_line_f0 as L, d9_cycles as D, v2, score as SC
text,notes=LN.LINES['moon']
ug,f0,cmd,art,y=L.render(text,notes,ear=SC.EAR_N>0)
t,f=D.cycles(ug); T=1/f
ev=sorted([(a,b) for k,p,a,b,*_ in art['events']])
far=np.array([all(not(a-0.06<=x<b+0.06) for a,b in ev) for x in t])
r=np.diff(np.log(T))  # relative period change
spike=(np.abs(r[:-1])>0.06)&(np.abs(r[1:])>0.06)&(np.sign(r[:-1])!=np.sign(r[1:]))
s=spike&far[1:-1]
print(sys.argv[1],'single-cycle period spikes (>6%% and back) away from consonants: %d; jitter (median |dT|/T) %.2f %%'%(s.sum(),100*np.median(np.abs(r[far[1:]]))))
print('  at', np.round(t[1:-1][s],3)[:20])
