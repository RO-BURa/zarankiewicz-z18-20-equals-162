# SAT model for the 18 by 20 case
import sys, itertools, argparse, json
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool, CNF
ap=argparse.ArgumentParser()
ap.add_argument('k',type=int)
ap.add_argument('--config',default=None,help='json list of 18 row-subsets of seven-columns')
ap.add_argument('--W',type=int,default=163)
ap.add_argument('--corerowmax',type=int,default=9)
ap.add_argument('--rowtriples',action='store_true')
ap.add_argument('-o',default='out.cnf')
a=ap.parse_args()
m,n,k=18,20,a.k
pool=IDPool(); cnf=CNF()
X=[[pool.id(('x',r,c)) for c in range(n)] for r in range(m)]
def amk(l,kk):
    if kk>=len(l): return
    cnf.extend(CardEnc.atmost(l,kk,vpool=pool,encoding=EncType.seqcounter).clauses)
def alk(l,kk):
    if kk<=0: return
    cnf.extend(CardEnc.atleast(l,kk,vpool=pool,encoding=EncType.seqcounter).clauses)
def eqk(l,kk):
    cnf.extend(CardEnc.equals(l,kk,vpool=pool,encoding=EncType.seqcounter).clauses)
col=lambda c:[X[r][c] for r in range(m)]
# K33: column triples
for T in itertools.combinations(range(n),3):
    ys=[]
    for r in range(m):
        y=pool.id(('yc',T,r)); cnf.append([-X[r][T[0]],-X[r][T[1]],-X[r][T[2]],y]); ys.append(y)
    amk(ys,2)
if a.rowtriples:
  for T in itertools.combinations(range(m),3):
    ys=[]
    for c in range(n):
        y=pool.id(('yr',T,c)); cnf.append([-X[T[0]][c],-X[T[1]][c],-X[T[2]][c],y]); ys.append(y)
    amk(ys,2)
# pair bounds: two columns share <=6 rows, two rows share <=6 cols
for i,j in itertools.combinations(range(n),2):
    zs=[]
    for r in range(m):
        z=pool.id(('pc',i,j,r)); cnf.append([-X[r][i],-X[r][j],z]); zs.append(z)
    amk(zs,6)
for i,j in itertools.combinations(range(m),2):
    zs=[]
    for c in range(n):
        z=pool.id(('pr',i,j,c)); cnf.append([-X[i][c],-X[j][c],z]); zs.append(z)
    amk(zs,6)
for c in range(k): eqk(col(c),7)
for c in range(k,n): alk(col(c),8)
allx=[x for row in X for x in row]
cnf.extend(CardEnc.equals(allx,a.W,vpool=pool,encoding=EncType.totalizer).clauses)
for r in range(m):
    amk(X[r][k:],a.corerowmax)
    alk(X[r],6)
    # meets >=1 seven -> deg>=7 ; >=2 -> >=8 ; all six (k=6) -> >=9
    # encode via implications using indicator s1,s2
    if k>=1:
        s1=pool.id(('s1',r)); 
        for c in range(k): cnf.append([-X[r][c],s1])
        cnf.extend([[-s1]+cl for cl in CardEnc.atleast(X[r],7,vpool=pool,encoding=EncType.seqcounter).clauses]) if False else None
config=json.loads(a.config) if a.config else None
if config:
    for r in range(m):
        for c in range(k):
            cnf.append([X[r][c]] if c in config[r] else [-X[r][c]])
    s=[len(config[r]) for r in range(m)]
    for r in range(m):
        need={0:6,1:7,2:8}.get(s[r],7)
        if k==6 and s[r]==6: need=9
        alk(X[r],need)
    # symmetry: rows with identical seven-pattern: lex order on core part (rows adjacent in same type)
    def lexge(A,B,tag):
        prev=None
        for i in range(len(A)):
            cnf.append(([-prev] if prev else [])+[A[i],-B[i]])
            if i==len(A)-1: break
            e=pool.id(('eq',tag,i)); base=[-prev] if prev else []
            cnf.append(base+[-A[i],-B[i],e]); cnf.append(base+[A[i],B[i],e]); prev=e
    for r in range(m-1):
        if config[r]==config[r+1]: lexge(X[r][k:],X[r+1][k:],('r',r))
    # core columns lex decreasing (all core columns interchangeable)
    for c in range(k,n-1): lexge(col(c),col(c+1),('c',c))
cnf.to_file(a.o)
print(pool.top,len(cnf.clauses),file=sys.stderr)
