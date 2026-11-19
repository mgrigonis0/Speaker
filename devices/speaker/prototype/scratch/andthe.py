import sys; sys.path.insert(0,'.')
import numpy as np, lines as LN, lyrics as LY, score as SC, v2, d14_line_f0 as L, parselmouth
text,notes=LN.LINES['moon']
ug,f0,cmd,art,y=L.render(text,notes,ear=True)
A=np.array(art['aopen']); vp=np.asarray(art['vp']); tt=np.arange(len(A))/v2.CPS
ev=sorted([(a,b,p) for k,p,a,b,*_ in art['events']])
print([(round(a,3),round(b,3),p) for a,b,p in ev if 1.7<a<2.75])
snd=parselmouth.Sound(y,44100); F=snd.to_formant_burg(time_step=0.005,max_number_of_formants=5,maximum_formant=5000)
P=snd.to_pitch_ac(time_step=0.005,pitch_floor=60,pitch_ceiling=600)
I=snd.to_intensity(time_step=0.005)
for t in np.arange(1.85,2.45,0.01):
    i=int(t*v2.CPS); am=A[i,int(0.3*A.shape[1]):].min(); ph=[p for a,b,p in ev if a<=t<b]
    print('%.2f %-3s minA %.3f vp %.2f  F0 %5.0f  F1 %5.0f F2 %5.0f  dB %4.1f'%(t,ph[0] if ph else '',am,vp[i],P.get_value_at_time(t) or 0,F.get_value_at_time(1,t),F.get_value_at_time(2,t),I.get_value(t)))
