# k=2 whole-case model with inclusion-maximality of the 149-one core (Davies' lemma for exactly two seven-columns).
import sys, itertools
sys.path.insert(0,'/tmp/zk/scripts'); import gen4
from gen4 import X, Out, R, N
from pysat.formula import IDPool
def build(coldeg,rowdeg,out,maximal=True,W=163,extra=None):
    k=2; bpath,top,ncl=gen4.base(k,9)
    m=N-k; pool=IDPool(start_from=top+1); o=Out(pool)
    col=lambda c:[X(r,c) for r in range(R)]
    assert len(coldeg)==m and sum(coldeg)==W-7*k
    for c in range(m): o.amk(col(c),coldeg[c]); o.alk(col(c),coldeg[c])
    if rowdeg:
        assert len(rowdeg)==R and sum(rowdeg)==W-7*k
        for r in range(R):
            row=[X(r,c) for c in range(m)]; o.amk(row,rowdeg[r]); o.alk(row,rowdeg[r])
    else:
        for r in range(R): o.alk([X(r,c) for c in range(m)],6)
    if maximal:
        z={}
        for T in itertools.combinations(range(R),3):
            a=[]
            for c in range(m):
                v=pool.id(); a.append(v)
                for r in T: o.cl.append([-v,X(r,c)])
            zt=pool.id(); z[T]=zt
            from pysat.card import CardEnc, EncType
            for cl in CardEnc.atleast(a,2,vpool=pool,encoding=EncType.seqcounter).clauses: o.cl.append([-zt]+cl)
        for r in range(R):
            others=[q for q in range(R) if q!=r]
            for c in range(m):
                cl=[X(r,c)]
                for r1,r2 in itertools.combinations(others,2):
                    w=pool.id(); cl.append(w)
                    o.cl.append([-w,X(r1,c)]); o.cl.append([-w,X(r2,c)]); o.cl.append([-w,z[tuple(sorted((r,r1,r2)))]])
                o.cl.append(cl)
    def lexge(A,B):
        prev=None
        for i in range(len(A)):
            o.cl.append(([-prev] if prev else [])+[A[i],-B[i]])
            if i==len(A)-1: break
            e=pool.id(); b=[-prev] if prev else []
            o.cl.append(b+[-A[i],-B[i],e]); o.cl.append(b+[A[i],B[i],e]); prev=e
    for r in range(R-1):
        if (not rowdeg) or rowdeg[r]==rowdeg[r+1]: lexge([X(r,c) for c in range(N)],[X(r+1,c) for c in range(N)])
    for c in range(m-1):
        if coldeg[c]==coldeg[c+1]: lexge(col(c),col(c+1))
    for c in range(m,N-1): lexge(col(c),col(c+1))
    if extra: o.cl.extend(extra)
    with open(out,'w') as f:
        f.write(f'p cnf {pool.top} {ncl+len(o.cl)}\n')
        with open(bpath) as b:
            for ch in iter(lambda:b.read(1<<22),''): f.write(ch)
        for c in o.cl: f.write(' '.join(map(str,c))+' 0\n')
if __name__=='__main__':
    cd=list(map(int,sys.argv[1].split(','))); rd=list(map(int,sys.argv[2].split(','))) if sys.argv[2]!='-' else None
    build(cd,rd,sys.argv[3])
