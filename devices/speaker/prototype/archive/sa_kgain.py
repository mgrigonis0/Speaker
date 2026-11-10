import sys; sys.path.insert(0,'.')
import numpy as np, singer as S, gate as GT
y,log=S.sing(GT.PHRASE,P0=10.0)
print('Pn',[round(p,2) for p in log['Pn']]); print('note_act',[round(a,3) for a in log['note_act']])
print('dfdp (Hz/cmH2O)',[round(x,2) for x in log['dfdp']]); print('dadf (CT/Hz)',[round(x,4) for x in log['dadf']])
print('kgain (CT per cmH2O)',[round(a*b,4) for a,b in zip(log['dfdp'],log['dadf'])])
