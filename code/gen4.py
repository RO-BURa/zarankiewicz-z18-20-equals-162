# Fast per-projection model: a cached base (static constraints) plus a small per-projection part.
import sys, itertools, os
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
R,N=18,20
def X(r,c): return r*N+c+1
class Out:
    def __init__(s,pool): s.cl=[]; s.pool=pool
    def amk(s,l,kk):
        if kk>=len(l): return
        if kk<0: s.cl.append([]); return
        s.cl.extend(CardEnc.atmost(l,kk,vpool=s.pool,encoding=EncType.seqcounter).clauses)
    def alk(s,l,kk):
        if kk<=0: return
        if kk>len(l): s.cl.append([]); return
        s.cl.extend(CardEnc.atleast(l,kk,vpool=s.pool,encoding=EncType.seqcounter).clauses)
def base(k,corerowmax=9):
    path=f'/tmp/zk/base/base_k{k}_c{corerowmax}.cnf'
    if os.path.exists(path):
        top,cl=open(path+'.meta').read().split(); return path,int(top),int(cl)
    os.makedirs('/tmp/zk/base',exist_ok=True)
    m=N-k
    pool=IDPool(start_from=R*N+1); o=Out(pool)
    col=lambda c:[X(r,c) for r in range(R)]
    for T in itertools.combinations(range(N),3):
        ys=[]
        for r in range(R):
            y=pool.id(('yc',T,r)); o.cl.append([-X(r,T[0]),-X(r,T[1]),-X(r,T[2]),y]); ys.append(y)
        o.amk(ys,2)
    for i,j in itertools.combinations(range(N),2):
        zs=[]
        for r in range(R):
            z=pool.id(('pc',i,j,r)); o.cl.append([-X(r,i),-X(r,j),z]); zs.append(z)
        o.amk(zs,6)
    for i,j in itertools.combinations(range(R),2):
        zs=[]
        for c in range(N):
            z=pool.id(('pr',i,j,c)); o.cl.append([-X(i,c),-X(j,c),z]); zs.append(z)
        o.amk(zs,6)
    sev=list(range(m,N)); need={1:7,2:8,3:7,4:7,5:7,6:9}
    for r in range(R):
        row=[X(r,c) for c in range(N)]
        o.alk(row,6)
        o.amk(row[:m],corerowmax)
        for s in range(1,min(k,6)+1):
            nd=need[s]
            for S in itertools.combinations(sev,s):
                o.alk(row+[-X(r,c) for c in S for _ in range(nd)],nd)
    for c in range(m,N):
        o.amk(col(c),7); o.alk(col(c),7)
    with open(path,'w') as f:
        for c in o.cl: f.write(' '.join(map(str,c))+' 0\n')
    open(path+'.meta','w').write(f'{pool.top} {len(o.cl)}')
    return path,pool.top,len(o.cl)
def build(k,t,blocks,prof,out,alpha=1,W=163,corerowmax=9):
    bpath,top,ncl=base(k,corerowmax)
    m=N-k
    pool=IDPool(start_from=top+1); o=Out(pool)
    col=lambda c:[X(r,c) for r in range(R)]
    mdeg=[]
    for i in range(t):
        for r in range(17): o.cl.append([X(r,i)] if blocks[r]>>i&1 else [-X(r,i)])
        o.cl.append([X(17,i)])
        mdeg.append(1+sum(blocks[r]>>i&1 for r in range(17)))
    for c in range(t,m): o.cl.append([-X(17,c)])
    deg=mdeg+list(prof)
    assert all(d>=8 for d in deg) and sum(deg)==W-7*k
    for j,c in enumerate(range(t,m)): o.amk(col(c),prof[j]); o.alk(col(c),prof[j])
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
            e=pool.id(); base_=[-prev] if prev else []
            o.cl.append(base_+[-A[i],-B[i],e]); o.cl.append(base_+[A[i],B[i],e]); prev=e
    for r in range(16):
        if blocks[r]==blocks[r+1]: lexge([X(r,c) for c in range(t,N)],[X(r+1,c) for c in range(t,N)])
    for c in range(t,m-1):
        if deg[c]==deg[c+1]: lexge(col(c),col(c+1))
    for c in range(m,N-1): lexge(col(c),col(c+1))
    with open(out,'w') as f:
        f.write(f'p cnf {pool.top} {ncl+len(o.cl)}\n')
        with open(bpath) as b:
            while True:
                chunk=b.read(1<<22)
                if not chunk: break
                f.write(chunk)
        for c in o.cl: f.write(' '.join(map(str,c))+' 0\n')
if __name__=='__main__':
    k,t=int(sys.argv[1]),int(sys.argv[2]); blocks=list(map(int,sys.argv[3].split())); prof=list(map(int,sys.argv[4].split(','))) if sys.argv[4] else []
    W=int(sys.argv[6]) if len(sys.argv)>6 else 163
    build(k,t,blocks,prof,sys.argv[5],W=W)
