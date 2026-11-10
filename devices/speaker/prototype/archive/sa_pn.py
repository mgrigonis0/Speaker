import sys; sys.path.insert(0,'.')
import numpy as np, singer as S, gate as GT
for P0 in (5.7,10.0):
    y,log=S.sing(GT.PHRASE,P0=P0); print(sys.argv[1],P0,'Pn',[round(p,2) for p in log['Pn']],flush=True)
