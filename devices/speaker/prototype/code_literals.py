"""Inventory of numeric literals in the modules the shipping singer imports (2026-11-04 audit).
Usage: python3 code_literals.py out.json  (run from prototype/). Classes: table (inside a list/tuple/dict of >= 4
numbers), named (module-level assignment), bare (inside code). Trivial values (0-4, 0.5, 10, 100, ints <= 16, epsilons)
and indices are skipped. Results and classification: research/map/code-literals.md."""
import ast, json, sys, re, os
from collections import Counter, defaultdict
mods=['singer','phys_glottis','phys_tract','mu_pool','glottis_posture','posture','vt_model','score','g_tract','g_anatomy','g_tongue','g_vowels','sv_fit','articulate','story_vt','g_cons','shipping','lyrics','judge','m3_row_measure','s3g_soft']
TRIV={0,1,2,3,4,0.5,10,100,1000,0.25}
pm=open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research', 'map', 'parameters.md')).read()
rows=[]
for m in mods:
    src=open(m+'.py').read(); L=src.split('\n'); t=ast.parse(src)
    par={c:n for n in ast.walk(t) for c in ast.iter_child_nodes(n)}
    def up(n):
        while n is not None: yield n; n=par.get(n)
    for n in ast.walk(t):
        if not(isinstance(n,ast.Constant) and type(n.value) in (int,float) and not isinstance(n.value,bool)): continue
        v=n.value; p=par[n]
        if isinstance(p,ast.UnaryOp): v=-v
        if abs(v) in TRIV or (isinstance(v,int) and abs(v)<=16): continue
        if abs(v)<1e-5 and abs(v)>0 and str(abs(v)).startswith('1e'): continue  # epsilons
        chain=list(up(p))
        if any(isinstance(q,ast.Subscript) and n in ast.walk(q.slice) for q in chain): continue
        # data table: inside a List/Tuple/Dict with >=4 numeric members
        table=False
        for q in chain:
            if isinstance(q,(ast.List,ast.Tuple,ast.Dict)):
                els=q.elts if not isinstance(q,ast.Dict) else q.values
                if sum(isinstance(e,(ast.Constant,ast.UnaryOp,ast.List,ast.Tuple)) for e in els)>=4: table=True;break
        fn=next((q.name for q in chain if isinstance(q,ast.FunctionDef)),'<module>')
        modname=None
        for q in chain:
            if isinstance(q,ast.Assign) and par.get(q) is t: modname=','.join(getattr(x,'id','?') for x in q.targets)
        line=L[n.lineno-1]
        # comment on this line or the previous comment-only line
        cm=line.split('#',1)[1].strip() if '#' in line else ''
        k=n.lineno-2
        while not cm and k>=0 and L[k].strip().startswith('#'): cm=L[k].strip()[1:].strip(); k-=1
        rows.append(dict(mod=m,line=n.lineno,fn=fn,val=v,table=table,name=modname,src=line.strip()[:160],cm=cm[:160],inmap=(modname is not None and modname.split(',')[0] in pm)))
json.dump(rows,open(sys.argv[1],'w'),indent=0)
c=Counter(('table' if r['table'] else 'named' if r['name'] else 'bare') for r in rows); print(c)
print('named in map', sum(r['inmap'] for r in rows if r['name'] and not r['table']), 'of', sum(1 for r in rows if r['name'] and not r['table']))
bare=[r for r in rows if not r['table'] and not r['name']]
print(Counter(r['mod'] for r in bare).most_common())
print('bare with comment',sum(1 for r in bare if r['cm']))
