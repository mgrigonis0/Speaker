import sys, os; sys.path.insert(0,'.'); import cfg, line_probe as LP, numpy as np
sh = float(sys.argv[1]) if len(sys.argv) > 1 else 0
y,fs,art=LP.render_ours('a dog a bog a dream',[(50+sh,.5),(50+sh,.5),(50+sh,.5),(50+sh,.5),(50+sh,.5),(50+sh,1.0)])
A=np.asarray(art['areas']); L=np.asarray(art['lens']); te=np.asarray(art['teeth']); nf=A.shape[0]; dur=len(y)/fs
print('areas', A.shape, 'lens', L.shape, 'dur %.2f'%dur)
for e in art['events']:
    if e[1] in ('d','b'):
        for tt in (e[3]-0.01, e[3]+0.005):
            i=min(int(tt/dur*nf), nf-1); a=A[i]; n=len(a); ln=float(np.atleast_1d(L)[min(i,len(np.atleast_1d(L))-1)]) if np.ndim(L) else float(L)
            k=int(np.argmin(a[int(0.55*n):]))+int(0.55*n); cell=ln/n
            print(e[1], 't %.3f'%tt, 'min area %.4f at %.2f cm behind lips, lip area %.2f, teeth %.2f'%(a[k], (n-1-k)*cell, a[-1], te[min(i,len(te)-1)]))
