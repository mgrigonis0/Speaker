import sys; sys.path.insert(0,'.')
import numpy as np, nose_tf as NT, v2
W=NT.W
def cellw(A,l,per=None,wall=True,wr=1.0,heat=False):
    A=max(A,1e-4); per=2*np.sqrt(np.pi*A) if per is None else per
    Zs=per/A**2*np.sqrt(W*NT.RHO*NT.MU/2)+1j*W*NT.RHO/A
    Yp=1j*W*A/(NT.RHO*NT.C**2)
    if heat: Yp=Yp+per*(1.4-1)/(NT.RHO*NT.C**2)*np.sqrt(0.0263*W/(2*1.2e-3*1.0e7))*0  # placeholder off
    if wall: Yp=Yp+1.0/((v2.WALL_R*wr+1j*W*v2.WALL_M+v2.WALL_K/(1j*W))/per)
    g=np.sqrt(Zs*Yp); Zc=np.sqrt(Zs/Yp); ch,sh=np.cosh(g*l),np.sinh(g*l)
    M=np.empty((len(W),2,2),complex); M[:,0,0]=ch;M[:,0,1]=Zc*sh;M[:,1,0]=sh/Zc;M[:,1,1]=ch; return M
(Am,Lm,vpm),(Av,Lv,vpv)=NT.frames('m')
nz=NT.nose_vtl('dang')
orig=NT.cell
for wr in (1,3,10,30):
    def c2(A,l,per=None,wall=True,_wr=wr):
        # nose cells are the ones called with per given
        return cellw(A,l,per,wall,_wr if per is not None else 1.0)
    NT.cell=c2
    for Rg in (0.0, 60.0):
        H=NT.solve(Am,Lm,vpm,nz)[0]
        if Rg>0:
            pass
        pk,dp=NT.peaks(H); b=NT.bands(H)-NT.bands(NT.solve(Av,Lv,vpv,nz)[0])
        print('nose wall R x%2d: peaks %s B1 %d B2 %d | m re aa %s err %.1f'%(wr,pk[:4],NT.bw(H,pk[0]),NT.bw(H,pk[1]),np.round(b,1),np.abs(b-NT.TGT['aa']).mean()))
        break
NT.cell=orig
