# Per-projection model: marked row (row 17) with t marked core columns; finds rest of the 18 by 20 matrix.
import sys, itertools, argparse
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool, CNF
ap=argparse.ArgumentParser()
ap.add_argument('k',type=int); ap.add_argument('t',type=int)
ap.add_argument('blocks'); ap.add_argument('profile',help='comma list of degrees of unmarked core columns, nonincreasing')
ap.add_argument('--alpha',type=int,default=1); ap.add_argument('--W',type=int,default=163)
ap.add_argument('--corerowmax',type=int,default=9)
ap.add_argument('-o',default='out.cnf')
a=ap.parse_args()
k,t,al=a.k,a.t,a.alpha; R,N=18,20; m=N-k
blocks=list(map(int,a.blocks.split())); assert len(blocks)==17
prof=list(map(int,a.profile.split(','))) if a.profile else []
assert len(prof)==m-t
pool=IDPool(); cnf=CNF()
X=[[pool.id(('x',r,c)) for c in range(N)] for r in range(R)]
def amk(l,kk):
    if kk>=len(l): return
    if kk<0: cnf.append([]); return
    cnf.extend(CardEnc.atmost(l,kk,vpool=pool,encoding=EncType.seqcounter).clauses)
def alk(l,kk):
    if kk<=0: return
    if kk>len(l): cnf.append([]); return
    cnf.extend(CardEnc.atleast(l,kk,vpool=pool,encoding=EncType.seqcounter).clauses)
def eqk(l,kk):
    amk(l,kk); alk(l,kk)
col=lambda c:[X[r][c] for r in range(R)]
# fixed marked columns
mdeg=[]
for i in range(t):
    for r in range(17):
        cnf.append([X[r][i]] if blocks[r]>>i&1 else [-X[r][i]])
    cnf.append([X[17][i]])
    mdeg.append(1+sum(blocks[r]>>i&1 for r in range(17)))
for c in range(t,m): cnf.append([-X[17][c]])
deg=mdeg+prof
assert all(d>=8 for d in deg) and sum(deg)==a.W-7*k, (deg,sum(deg))
for j,c in enumerate(range(t,m)): eqk(col(c),prof[j])
for c in range(m,N): eqk(col(c),7)
# score: sum_j x_rj (al + e_j) <= P
coef=[al+d-8 for d in deg]
P=sum(coef[:t])
for r in range(R):
    lits=[]
    for c in range(m): lits+= [X[r][c]]*coef[c]
    if r<17:
        amk(lits,P)
    amk(X[r][:m],a.corerowmax)
# K33 column triples
for T in itertools.combinations(range(N),3):
    if all(c<t for c in T): continue
    ys=[]
    for r in range(R):
        y=pool.id(('yc',T,r)); cnf.append([-X[r][T[0]],-X[r][T[1]],-X[r][T[2]],y]); ys.append(y)
    amk(ys,2)
for i,j in itertools.combinations(range(N),2):
    zs=[]
    for r in range(R):
        z=pool.id(('pc',i,j,r)); cnf.append([-X[r][i],-X[r][j],z]); zs.append(z)
    amk(zs,6)
for i,j in itertools.combinations(range(R),2):
    zs=[]
    for c in range(N):
        z=pool.id(('pr',i,j,c)); cnf.append([-X[i][c],-X[j][c],z]); zs.append(z)
    amk(zs,6)
sev=list(range(m,N))
need={1:7,2:8,3:7,4:7,5:7,6:9}
for r in range(R):
    alk(X[r],6)
    for s in range(1,k+1):
        if s>6: continue
        nd=need[s]
        for S in itertools.combinations(sev,s):
            alk(X[r]+[-X[r][c] for c in S for _ in range(nd)],nd)
# total weight implied by column degrees. symmetry breaking
def lexge(A,B,tag):
    prev=None
    for i in range(len(A)):
        cnf.append(([-prev] if prev else [])+[A[i],-B[i]])
        if i==len(A)-1: break
        e=pool.id(('eq',tag,i)); base=[-prev] if prev else []
        cnf.append(base+[-A[i],-B[i],e]); cnf.append(base+[A[i],B[i],e]); prev=e
for r in range(16):
    if blocks[r]==blocks[r+1]: lexge(X[r][t:],X[r+1][t:],('r',r))
for c in range(t,m-1):
    if deg[c]==deg[c+1]: lexge(col(c),col(c+1),('c',c))
for c in range(m,N-1): lexge(col(c),col(c+1),('s',c))
cnf.to_file(a.o)
print(pool.top,len(cnf.clauses),file=sys.stderr)
