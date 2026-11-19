import numpy as np, json, sys, fric_probe as FP
from scipy.signal import find_peaks
def ld(f): return np.array([[float(v) for v in l.split()[:2]] for l in open(f) if l.strip() and not l.lstrip()[0] in '#f'])
def run(sub,snd):
    r=json.load(open('../research/runs/c3/dvtd_%s_%s.json'%(sub,snd))); A=np.array(r['A_cm2']); L=r['length_cm']
    F=np.arange(100,10000,5.0); M=FP.chain(A,L/len(A),F)
    v=np.stack([FP.zrad(A[-1],F),np.ones_like(F,complex)],1)[:,:,None]
    for c in range(len(A)-1,-1,-1): v=M[c]@v
    H=np.abs(1/v[:,1,0]); b='/home/claude/data/dvtd/subject-%s/%s-%s/%s-%s'%(sub[1],sub,snd,sub,snd)
    d=ld(b+'-vvtf-calculated.txt'); dm=ld(b+'-vvtf-measured.txt')
    def pk(f,h):
        s=(f>=100)&(f<10000); i,_=find_peaks(20*np.log10(h[s]+1e-12),prominence=6); return np.round(f[s][i]).astype(int).tolist()[:8]
    print(snd); print('  ours 1D ',pk(F,H)); print('  FEM 3D  ',pk(d[:,0],d[:,1])); print('  measured',pk(dm[:,0],dm[:,1]))
run(sys.argv[1],sys.argv[2])
