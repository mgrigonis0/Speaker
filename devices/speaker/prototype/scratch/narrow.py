import sys, os; sys.path.insert(0,'.')
import numpy as np, v2, d10_sens as S, nose_tf as NT
wr=float(sys.argv[1]); v2.WALL_R=wr
if len(sys.argv)>2: v2.WALL_M=float(sys.argv[2]); v2.WALL_K=v2.WALL_M*(2*np.pi*30)**2
A,L=S.aa_plan(); base=None
for la in (2.0,0.2,0.1,0.05,0.03):
    AA=A.copy(); AA[-2:]=la
    H=NT.solve(AA,L,0.0,NT.nose_default())[0]; pk=NT.peaks(H,60,2000)[0]; b=NT.bw(H,pk[0]) if pk else -1
    r=S.held(A,L,lip=la); base=base or r['f0']
    print('wallR %5.0f M %.1f lip %.2f: tract F1 %4d Hz B1 %3d | F0 %6.1f (%+.1f st) collide %s'%(wr,v2.WALL_M,la,pk[0] if pk else -1,b,r['f0'],12*np.log2(r['f0']/base),r['collide']))
