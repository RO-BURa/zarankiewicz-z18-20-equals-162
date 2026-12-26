import sys, itertools, argparse
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool, CNF
ap=argparse.ArgumentParser()
ap.add_argument('m',type=int); ap.add_argument('n',type=int); ap.add_argument('W',type=int)
ap.add_argument('--rmin',type=int,default=0); ap.add_argument('--cmin',type=int,default=0)
ap.add_argument('--rmax',type=int,default=99); ap.add_argument('--cmax',type=int,default=99)
ap.add_argument('--both',action='store_true'); ap.add_argument('--nolex',action='store_true')
ap.add_argument('-o',default='out.cnf')
a=ap.parse_args()
m,n=a.m,a.n
pool=IDPool()
X=[[pool.id(('x',r,c)) for c in range(n)] for r in range(m)]
cnf=CNF()
def amk(lits,k):
    e=CardEnc.atmost(lits,k,vpool=pool,encoding=EncType.seqcounter); cnf.extend(e.clauses)
def alk(lits,k):
    if k<=0: return
    e=CardEnc.atleast(lits,k,vpool=pool,encoding=EncType.seqcounter); cnf.extend(e.clauses)
def triples(lines_a, lines_b, get):
    # for each triple of lines in a, at most 2 lines in b contain all three
    for T in itertools.combinations(range(lines_a),3):
        ys=[]
        for b in range(lines_b):
            y=pool.id(('y',lines_a,T,b))
            cnf.append([-get(T[0],b),-get(T[1],b),-get(T[2],b),y])
            ys.append(y)
        amk(ys,2)
triples(n,m,lambda c,r:X[r][c])
if a.both: triples(m,n,lambda r,c:X[r][c])
for r in range(m):
    alk(X[r],a.rmin)
    if a.rmax<n: amk(X[r],a.rmax)
for c in range(n):
    col=[X[r][c] for r in range(m)]
    alk(col,a.cmin)
    if a.cmax<m: amk(col,a.cmax)
allx=[x for row in X for x in row]
e=CardEnc.atleast(allx,a.W,vpool=pool,encoding=EncType.totalizer); cnf.extend(e.clauses)
def lexge(A,B):
    # A >=lex B (A[0] most significant), standard encoding with eq-prefix vars
    k=len(A); eq=pool.id(('eq0',id(A),tuple(A[:1]),tuple(B[:1])))
    prev=None
    for i in range(k):
        # prefix equal up to i-1 => A[i]>=B[i]
        if prev is None: cnf.append([A[i],-B[i]])
        else: cnf.append([-prev,A[i],-B[i]])
        if i==k-1: break
        e=pool.id(('eq',tuple(A),tuple(B),i))
        # e -> prev and A[i]==B[i]  (only need: prev & A[i]==B[i] -> e)
        base=[] if prev is None else [-prev]
        cnf.append(base+[-A[i],-B[i],e]); cnf.append(base+[A[i],B[i],e])
        prev=e
if not a.nolex:
    for r in range(m-1): lexge(X[r],X[r+1])
    for c in range(n-1): lexge([X[r][c] for r in range(m)],[X[r][c+1] for r in range(m)])
cnf.to_file(a.o)
print(pool.top,len(cnf.clauses),file=sys.stderr)
