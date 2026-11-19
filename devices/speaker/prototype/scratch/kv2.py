import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, d14_line_f0 as L
ug,f0,cmd,art,y=L.render(*LN.LINES['moon'],ear=False)
k=[(a,b) for kk,p,a,b,*_ in art['events'] if p=='k'][0]; sr=44100
edges=[250,500,1000,2000,4000,6000,8000,11000]
x=y[int((k[1]+0.010)*sr):int((k[1]+0.025)*sr)]; S=np.abs(np.fft.rfft(x*np.hanning(len(x)),2048))**2; fr=np.fft.rfftfreq(2048,1/sr)
x2=y[int((k[1]+0.10)*sr):int((k[1]+0.115)*sr)]; S2=np.abs(np.fft.rfft(x2*np.hanning(len(x2)),2048))**2
e=[10*np.log10(S[(fr>=edges[i])&(fr<edges[i+1])].sum()/S2.sum()+1e-12) for i in range(len(edges)-1)]
print('%-8s burst bands re the vowel total (dB): %s'%(sys.argv[1],' '.join('%6.1f'%v for v in e)))
