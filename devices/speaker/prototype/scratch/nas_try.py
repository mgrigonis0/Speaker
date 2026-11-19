import os, sys, numpy as np
sys.path.insert(0,'.')
import atlas as AT, human_bench as HB, nasal_probe as NP
refs=AT.load_refs(); tag=os.environ.get('TAG','x'); rows=[]; ds=[]
for p in ('m','n'):
    for v in AT.CTX:
        seg=AT.vcv(v,p,refs[p]['dur']); path,s=AT.render_seg(seg,'%s_%s_%s_%s'%(v,p,v,tag))
        sr,x=HB.read_wav(path); o=NP.toks(path,s); rows.append(o[0][1])
        F=[F for q,F in AT.feats_of(x,sr,s)][1]; ds.append((p,AT.dist(F,refs[p])))
print(tag,'murmur re vowel median (60-500/0.5-1/1-2/2-3/3-5 kHz):',np.round(np.median(rows,0),1),' men [-0.3 -19.8 -18.7 -13.2 -19.2]')
for p in ('m','n'): print('   ',p,'atlas distance median %.1f (p90 %.1f)'%(np.median([d for q,d in ds if q==p]),refs[p]['p90']))
