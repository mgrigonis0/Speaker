import sys, os; sys.path.insert(0,'.'); import cfg, voice, score as SC, v2, numpy as np, inspect
src=inspect.getsource(v2.impulse).replace('def impulse(areas, L, walls=True, bll=None, piri=True, dur=0.4, rad=True):','def impulse2(areas, L, a0=-1.0, walls=True, bll=None, piri=True, dur=0.4, rad=True):').replace('a0s = np.full(N, -1.0)','a0s = np.full(N, a0)')
ns=v2.__dict__; exec(src, ns)
B=[(300,600),(600,1000),(1000,1600),(1600,2200),(2200,2800),(2800,3500),(3500,4500)]
def bands(o):
  n=1<<17; H=20*np.log10(np.abs(np.fft.rfft(o,n))+1e-20); f=np.fft.rfftfreq(n,1/v2.FS)
  return np.array([H[(f>=a)&(f<b)].mean() for a,b in B])
for w in sys.argv[1].split(','):
  y,sr,art,M = voice.sing(w,[(55,1.6)])
  A=np.asarray(art['areas'])[int(0.9*v2.CPS)]; L=float(np.asarray(art['lens'])[int(0.9*v2.CPS)])
  b0=bands(ns['impulse2'](A,L,-1.0))
  for a0 in (0.015,0.025,0.04):
    print(os.environ['V2_BODY'], w, a0, ' '.join('%+.1f'%x for x in bands(ns['impulse2'](A,L,a0))-b0), flush=True)
