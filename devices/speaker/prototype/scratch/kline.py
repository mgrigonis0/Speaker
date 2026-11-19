import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, d14_line_f0 as L
B=((500,1000),(1000,2000),(2000,4000),(4000,8000))
ug,f0,cmd,art,y=L.render(*LN.LINES['moon'],ear=True)
k=[(a,b) for kk,p,a,b,*_ in art['events'] if p=='k'][0]; sr=44100
x=y[int((k[1]-0.004)*sr):int((k[1]+0.020)*sr)]; x=x*np.hanning(len(x)); S=np.abs(np.fft.rfft(x,4096))**2; fr=np.fft.rfftfreq(4096,1/sr)
e=np.array([S[(fr>=a)&(fr<b)].sum() for a,b in B])+1e-20
print(sys.argv[1],'line k burst shares 0.5-1/1-2/2-4/4-8 kHz:',np.round(10*np.log10(e/e.sum()),1),' (men k before back vowels: -1.5 -6.4 -15.0 -21.4)')
