import sys,os; sys.path.insert(0,'.')
import human_bench as HB
try:
    HB.render('JLEE_sing_05',1,'nf'); import json; J=json.load(open(HB.REN+'/hb_JLEE_sing_05_p01_nf.json')); print('nonfinite_at',J['health']['nonfinite_at'])
except Exception as e: print('ERR',repr(e)[:200])
