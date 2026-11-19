import sys; sys.path.insert(0,'.')
import numpy as np, atlas as AT, human_bench as HB, v2, d9_cycles as D
c=sys.argv[1]; seg=AT.vcv('aa',c,AT.load_refs()[c]['dur']); off=HB.LEAD-seg[0][0]
import score as SC
real=SC.timeline; SC.timeline=lambda s,P0=5.7: HB.timeline_from(seg); art=SC.build([],v2.CPS); SC.timeline=real
cps=v2.CPS; nf=len(art['lens']); N=int(nf/cps*v2.FS)
y,ug,ag=v2.synth(np.array(art['aopen'],float),np.asarray(art['lens']),np.asarray(art['vp']),np.asarray(art['addu']),np.full(nf,AT.F0),SC.breath(np.full(nf,AT.F0),cps,N),teeth=art['teeth'],holds=[])
ug=np.asarray(ug,float); ag=np.asarray(ag,float)
t,f=D.cycles(ug); b=seg[1][1]+off; a=seg[1][0]+off; ref=np.median(f[(t>b+0.15)&(t<b+0.22)])
addu=np.asarray(art['addu']); A=np.array(art['aopen'])
for tt,ff in zip(t,f):
    if a-0.08<tt<b+0.08:
        i0=int((tt-1/ff)*v2.FS); i1=int(tt*v2.FS); fr=int(tt*cps)
        print('%+4.0f ms  %+5.1f st  min glottal area %.4f  addu %.2f  oral min %.3f  flow mean %.0f' % ((tt-b)*1000,12*np.log2(ff/ref),ag[i0:i1].min(),addu[fr],A[fr].min(),ug[i0:i1].mean()))
