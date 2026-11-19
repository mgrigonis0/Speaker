import sys, os, glob; sys.path.insert(0,'.')
import human_bench as HB, atlas as AT
want={'boat':['b','ow','t'],'down':['d','aw','n'],'gently':['jh','eh','n','t','l','iy'],'gent':['jh','eh','n','t'],'oat':['ow','t'],'bow':['b','ow']}
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB,'*.txt'))):
    name=os.path.basename(f)[:-4]
    pass
    seg=[s for s in HB.labels(name)]
    ph=[p for a,b,p in seg]
    for w,q in want.items():
        for i in range(len(ph)-len(q)+1):
            if ph[i:i+len(q)]==q:
                print(w,name,round(seg[i][0],2),round(seg[i+len(q)-1][1],2),[(p,round(b-a,3)) for a,b,p in seg[i:i+len(q)]])
