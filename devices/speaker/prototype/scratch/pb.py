import sys; sys.path.insert(0,'.')
import numpy as np, atlas as AT, human_bench as HB, v2, score as SC, d9_cycles as D
v2.TRACE=1
for c in ('p','b','d'):
    seg=AT.vcv('aa',c,0.1); off=HB.LEAD-seg[0][0]
    real=SC.timeline; SC.timeline=lambda s,P0=5.7: HB.timeline_from(seg); art=SC.build([],v2.CPS); SC.timeline=real
    nf=len(art['lens']); N=int(nf/v2.CPS*v2.FS)
    hv=[(a,b) for k,ph,a,b,p in art['events'] if b>a and ph in ('b','d','g')]
    y,ug,ag=v2.synth(np.array(art['aopen'],float),np.asarray(art['lens']),np.asarray(art['vp']),np.asarray(art['addu']),np.full(nf,AT.F0),SC.breath(np.full(nf,AT.F0),v2.CPS,N),teeth=art['teeth'],holds=hv)
    tr=np.asarray(v2.LAST_TRACE); a,b=seg[1][0]+off,seg[1][1]+off
    ts=np.linspace(a,b,6)
    q=np.linspace(a,b,5); print(c,'mean Poral per quarter of the hold (cmH2O):',' '.join('%.2f'%(tr[int(q[k]*v2.FS):int(q[k+1]*v2.FS),4].mean()/v2.CMH2O) for k in range(4)))
