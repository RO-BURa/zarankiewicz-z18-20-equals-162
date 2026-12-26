# Whole-case model for small k: given core column degrees and core row degrees (rows sorted by core degree).
import sys, os
sys.path.insert(0,'/tmp/zk/scripts'); import gen4
from gen4 import X, Out, R, N
from pysat.formula import IDPool
def build(k,coldeg,rowdeg,out,W=163,corerowmax=9,extra_lex=True):
    bpath,top,ncl=gen4.base(k,corerowmax)
    m=N-k; pool=IDPool(start_from=top+1); o=Out(pool)
    col=lambda c:[X(r,c) for r in range(R)]
    assert len(coldeg)==m and sum(coldeg)==W-7*k and len(rowdeg)==R and sum(rowdeg)==W-7*k
    for c in range(m): o.amk(col(c),coldeg[c]); o.alk(col(c),coldeg[c])
    for r in range(R):
        row=[X(r,c) for c in range(m)]; o.amk(row,rowdeg[r]); o.alk(row,rowdeg[r])
    def lexge(A,B):
        prev=None
        for i in range(len(A)):
            o.cl.append(([-prev] if prev else [])+[A[i],-B[i]])
            if i==len(A)-1: break
            e=pool.id(); b=[-prev] if prev else []
            o.cl.append(b+[-A[i],-B[i],e]); o.cl.append(b+[A[i],B[i],e]); prev=e
    for r in range(R-1):
        if rowdeg[r]==rowdeg[r+1]: lexge([X(r,c) for c in range(N)],[X(r+1,c) for c in range(N)])
    for c in range(m-1):
        if coldeg[c]==coldeg[c+1]: lexge(col(c),col(c+1))
    for c in range(m,N-1): lexge(col(c),col(c+1))
    with open(out,'w') as f:
        f.write(f'p cnf {pool.top} {ncl+len(o.cl)}\n')
        with open(bpath) as b:
            for ch in iter(lambda:b.read(1<<22),''): f.write(ch)
        for c in o.cl: f.write(' '.join(map(str,c))+' 0\n')
if __name__=='__main__':
    k=int(sys.argv[1]); cd=list(map(int,sys.argv[2].split(','))); rd=list(map(int,sys.argv[3].split(',')))
    build(k,cd,rd,sys.argv[4])
