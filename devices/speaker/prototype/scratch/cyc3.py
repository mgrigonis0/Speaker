import sys; sys.path.insert(0,'.')
import numpy as np, atlas as AT, human_bench as HB, v2, d9_cycles as D, score as SC
c=sys.argv[1]; seg=AT.vcv('aa',c,AT.load_refs()[c]['dur']); off=HB.LEAD-seg[0][0]
real=SC.timeline; SC.timeline=lambda s,P0=5.7: HB.timeline_from(seg); art=SC.build([],v2.CPS); SC.timeline=real
cps=v2.CPS; nf=len(art['lens']); N=int(nf/cps*v2.FS)
A=np.array(art['aopen'],float); add=np.asarray(art['addu']); b=seg[1][1]+off; a=seg[1][0]+off
iv=int((b+0.15)*cps)
for tag,AA,ad in (('plan',A,add),('no abduction (addu 1)',A,np.ones(nf)),('vowel tract, plan abduction',np.repeat(A[iv:iv+1],nf,0),add)):
    y,ug,ag=v2.synth(AA,np.asarray(art['lens']),np.asarray(art['vp']),ad,np.full(nf,AT.F0),SC.breath(np.full(nf,AT.F0),cps,N),teeth=art['teeth'],holds=[])
    t,f=D.cycles(np.asarray(ug,float)); ref=np.median(f[(t>b+0.15)&(t<b+0.22)])
    s=(t>a-0.08)&(t<b+0.08); st=12*np.log2(f[s]/ref)
    print('%-30s cycles %2d, lowest %+.1f st, mean %+.1f st | %s'%(tag,s.sum(),st.min() if len(st) else 0,st.mean() if len(st) else 0,' '.join('%+.0f'%x for x in st)))
