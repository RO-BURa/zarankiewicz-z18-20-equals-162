# Coarse cube: marked row 17 with t marked core columns of given degrees; blocks left to the solver.
import sys, os
sys.path.insert(0,'/tmp/zk/scripts'); import gen4
from gen4 import X, Out, R, N
from pysat.formula import IDPool
def build(k,t,mdeg,prof,out,alpha=1,W=163,corerowmax=9,extra=None):
    bpath,top,ncl=gen4.base(k,corerowmax)
    m=N-k; pool=IDPool(start_from=top+1); o=Out(pool)
    col=lambda c:[X(r,c) for r in range(R)]
    for i in range(t): o.cl.append([X(17,i)])
    for c in range(t,m): o.cl.append([-X(17,c)])
    deg=list(mdeg)+list(prof); assert sum(deg)==W-7*k and all(d>=8 for d in deg)
    for c in range(m): o.amk(col(c),deg[c]); o.alk(col(c),deg[c])
    coef=[alpha+d-8 for d in deg]; P=sum(coef[:t])
    for r in range(17):
        lits=[]
        for c in range(m): lits+=[X(r,c)]*coef[c]
        o.amk(lits,P)
    def lexge(A,B):
        prev=None
        for i in range(len(A)):
            o.cl.append(([-prev] if prev else [])+[A[i],-B[i]])
            if i==len(A)-1: break
            e=pool.id(); b=[-prev] if prev else []
            o.cl.append(b+[-A[i],-B[i],e]); o.cl.append(b+[A[i],B[i],e]); prev=e
    for r in range(16): lexge([X(r,c) for c in range(N)],[X(r+1,c) for c in range(N)])
    for c in range(m-1):
        if deg[c]==deg[c+1] and (c<t)==(c+1<t): lexge(col(c),col(c+1))
    for c in range(m,N-1): lexge(col(c),col(c+1))
    if extra: o.cl.extend(extra)
    with open(out,'w') as f:
        f.write(f'p cnf {pool.top} {ncl+len(o.cl)}\n')
        with open(bpath) as b:
            for ch in iter(lambda:b.read(1<<22),''): f.write(ch)
        for c in o.cl: f.write(' '.join(map(str,c))+' 0\n')
if __name__=='__main__':
    k,t=int(sys.argv[1]),int(sys.argv[2]); md=list(map(int,sys.argv[3].split(','))); pr=list(map(int,sys.argv[4].split(',')))
    build(k,t,md,pr,sys.argv[5],W=int(sys.argv[6]) if len(sys.argv)>6 else 163)
