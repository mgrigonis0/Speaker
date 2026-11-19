import sys; sys.path.insert(0,'.')
import numpy as np, human_bench as HB, lines as LN, lyrics as LY, score as SC, v2
art=SC.build(LY.parse(*LN.LINES['moon']),v2.CPS); k=[(a,b) for kk,p,a,b,*_ in art['events'] if p=='k'][0]
sr,y=HB.read_wav(sys.argv[1]); print('k hold %.3f-%.3f'%k)
edges=[250,500,1000,2000,4000,6000,8000,11000]
for t in np.arange(k[0]-0.02,k[1]+0.05,0.005):
    x=y[int(t*sr):int((t+0.005)*sr)]; S=np.abs(np.fft.rfft(x*np.hanning(len(x)),1024))**2; fr=np.fft.rfftfreq(1024,1/sr)
    e=[10*np.log10(S[(fr>=edges[i])&(fr<edges[i+1])].sum()+1e-9) for i in range(len(edges)-1)]
    print('%.3f %s'%(t,' '.join('%5.1f'%v for v in e)))
