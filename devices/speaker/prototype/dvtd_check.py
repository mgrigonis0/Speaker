"""C3 step 1: our 1D method on the Dresden man's measured tracts (g_dvtd.py area functions, teeth included).
  python3 dvtd_check.py res s1 11-bass-s     resonances: ours 1D vs Dresden FEM 3D and measured (U_lips / U_glottis)
  python3 dvtd_check.py noise s1 11-bass-s   the replica's flow noise (1.5 W) vs our probe: st3b source (f_c = 0.15 v/d,
                                              order 1 / 2) at each point from the exit to the lips
"""
import numpy as np, json, sys, fric_probe as FP
from scipy.signal import find_peaks
def ld(f): return np.array([[float(v) for v in l.split()[:2]] for l in open(f) if l.strip() and not l.lstrip()[0] in '#f'])
def res(sub,snd):
    r=json.load(open('../research/runs/c3/dvtd_%s_%s.json'%(sub,snd))); A=np.array(r['A_cm2']); L=r['length_cm']
    F=np.arange(100,10000,5.0); M=FP.chain(A,L/len(A),F)
    v=np.stack([FP.zrad(A[-1],F),np.ones_like(F,complex)],1)[:,:,None]
    for c in range(len(A)-1,-1,-1): v=M[c]@v
    H=np.abs(1/v[:,1,0]); b='/home/claude/data/dvtd/subject-%s/%s-%s/%s-%s'%(sub[1],sub,snd,sub,snd)
    d=ld(b+'-vvtf-calculated.txt'); dm=ld(b+'-vvtf-measured.txt')
    def pk(f,h):
        s=(f>=100)&(f<10000); i,_=find_peaks(20*np.log10(h[s]+1e-12),prominence=6); return np.round(f[s][i]).astype(int).tolist()[:8]
    print(snd); print('  ours 1D ',pk(F,H)); print('  FEM 3D  ',pk(d[:,0],d[:,1])); print('  measured',pk(dm[:,0],dm[:,1]))


def noise(sub,snd,col=2):
    
    r=json.load(open('../research/runs/c3/dvtd_%s_%s.json'%(sub,snd))); A=np.array(r['A_cm2']); L=r['length_cm']; n=len(A); dx=L/n
    b='/home/claude/data/dvtd/subject-%s/%s-%s/%s-%s'%(sub[1],sub,snd,sub,snd)
    P=np.array([[float(v) for v in l.split()] for l in open(b+'-noise-psd.txt') if l.strip() and l[0] not in '#f'])
    meta=[l.split() for l in open(b+'-noise-metadata.txt') if l.strip() and l[0]!='#' and not l.startswith('power')]
    U=float(meta[col][1])*1e6     # cm3/s
    F=P[:,0]; sel=F>=1000
    def bands(f,p):
        B=((1000,4000),(4000,8000),(8000,12000),(12000,20000))
        x=np.array([10*np.log10(p[(f>=lo)&(f<hi)].sum()+1e-30) for lo,hi in B]); s=(f>=1000)&(f<10000)
        return np.round(x-x.max(),1), int((f[s]*p[s]).sum()/p[s].sum())
    print(snd,'replica (%.0f cm3/s)'%U, *bands(F,P[:,col+1]))
    k=int(np.argmin(A)); amin=A[k]
    e=k
    while e+1<n and A[e+1]<amin+0.2: e+=1
    x_exit=(n-(e+1))*dx
    v=U/amin; d=np.sqrt(4*amin/np.pi); fc=0.15*v/d
    print('  amin %.3f, exit %.2f cm behind the lips, v %.0f cm/s, d %.2f cm, fc %.0f Hz'%(amin,x_exit,v,d,fc))
    for order in (1,2):
      for x in np.arange(x_exit,-0.01,-0.2):
        H=FP.transfer(A,L,max(x,0.0),f=F)**2/(1+(F/fc)**(2*order))
        print('  order %d src %.1f cm behind lips:'%(order,x),*bands(F,H))

if __name__ == '__main__':
    {'res': res, 'noise': noise}[sys.argv[1]](sys.argv[2], sys.argv[3])
