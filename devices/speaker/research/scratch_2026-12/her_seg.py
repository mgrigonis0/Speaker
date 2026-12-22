import sys, numpy as np, pickle; sys.path.insert(0,'.'); import cfg, voice
TEXT='row row row your boat gently down the stream'
MEL=[(0,3),(0,3),(0,2),(2,1),(4,3),(4,2),(2,1),(4,2),(5,1),(7,6)]
NOTES=[(55.0+p,0.25*d) for p,d in MEL]
y,sr,art,M=voice.sing(TEXT,NOTES)
import os; np.save(os.environ.get('OUT','/tmp/her_y.npy'),np.asarray(y,float)); pickle.dump(M,open(os.environ.get('OUT','/tmp/her_y.npy')+'.M.pkl','wb'))
print(sr, type(M), (list(M.keys()) if isinstance(M,dict) else None))
