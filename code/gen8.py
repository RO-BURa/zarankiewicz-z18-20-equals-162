# Per-projection model for k=2 with Davies' inclusion-maximality of the core added.
import sys, itertools
sys.path.insert(0,'/tmp/zk/scripts'); import gen4
from gen4 import X, Out, R, N
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
def maximal_clauses(pool, m):
    cl=[]; z={}
    for T in itertools.combinations(range(R),3):
        a=[]
        for c in range(m):
            v=pool.id(); a.append(v)
            for r in T: cl.append([-v,X(r,c)])
        zt=pool.id(); z[T]=zt
        for c2 in CardEnc.atleast(a,2,vpool=pool,encoding=EncType.seqcounter).clauses: cl.append([-zt]+c2)
    for r in range(R):
        others=[q for q in range(R) if q!=r]
        for c in range(m):
            big=[X(r,c)]
            for r1,r2 in itertools.combinations(others,2):
                w=pool.id(); big.append(w)
                cl+= [[-w,X(r1,c)],[-w,X(r2,c)],[-w,z[tuple(sorted((r,r1,r2)))]]]
            cl.append(big)
    return cl
def build(t,blocks,prof,out,alpha=2,W=163):
    k=2; tmp=out+'.tmp'
    gen4.build(k,t,blocks,prof,tmp,alpha=alpha,W=W)
    with open(tmp) as f:
        hdr=f.readline().split(); top=int(hdr[2]); n=int(hdr[3])
        pool=IDPool(start_from=top+1)
        cl=maximal_clauses(pool,N-k)
        with open(out,'w') as g:
            g.write(f'p cnf {pool.top} {n+len(cl)}\n')
            for ch in iter(lambda:f.read(1<<22),''): g.write(ch)
            for c in cl: g.write(' '.join(map(str,c))+' 0\n')
    import os; os.remove(tmp)
