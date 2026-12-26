# Decide hard projections by SAT with LRAT proofs checked by lrat-check. One call per degree profile.
import sys, os, subprocess, argparse, json, time, hashlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/tmp/zk/scripts'); import gen4
ap=argparse.ArgumentParser()
ap.add_argument('k',type=int); ap.add_argument('t',type=int); ap.add_argument('hardfile')
ap.add_argument('--jobs',type=int,default=4); ap.add_argument('--alpha',type=int,default=1)
ap.add_argument('--work',default='/tmp/zk/sat'); ap.add_argument('--log',required=True)
ap.add_argument('--keep',action='store_true')
ap.add_argument('--qmin',type=int,default=0); ap.add_argument('--qmax',type=int,default=10000)
a=ap.parse_args()
k,t,al=a.k,a.t,a.alpha; W=163; m=20-k; T=W-7*k; E=T-8*m
os.makedirs(a.work,exist_ok=True)
gen4.base(k)
done=set()
if os.path.exists(a.log):
    for l in open(a.log): done.add(json.loads(l)['line'])
def profiles(blocks):
    mdeg=[1+sum(b>>i&1 for b in blocks) for i in range(t)]
    if any(d<8 for d in mdeg): return []
    me=[d-8 for d in mdeg]; rem=E-sum(me)
    if rem<0: return []
    P=al*t+sum(me); out=[]
    def rec(left,extra,hi,acc):
        if left==0:
            Q=sum(e*e for e in me)+sum(e*e for e in acc)
            if extra==0 and al*T+8*E+Q<=18*P and a.qmin<=Q<=a.qmax:
                out.append([8+e for e in acc])
            return
        for e in range(min(hi,extra,9),-1,-1):
            if e*left<extra: break
            rec(left-1,extra-e,e,acc+[e])
    rec(m-t,rem,9,[]); return out
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for ch in iter(lambda:f.read(1<<22),b''): h.update(ch)
    return h.hexdigest()
def solve(line):
    blocks=list(map(int,line.split())); res=[]
    for pr in profiles(blocks):
        tag=hashlib.sha1(f'{k}|{t}|{line}|{pr}'.encode()).hexdigest()[:16]
        cnf=f'{a.work}/{tag}.cnf'; prf=f'{a.work}/{tag}.lrat'
        gen4.build(k,t,blocks,pr,cnf,alpha=al)
        st=time.time()
        p=subprocess.run(['/tmp/tools/cadical','-q','--lrat','--binary=false',cnf,prf],capture_output=True,text=True)
        dt=time.time()-st
        if p.returncode==20:
            c=subprocess.run(['/tmp/tools/lrat-check',cnf,prf],capture_output=True,text=True).stdout
            ok='c VERIFIED' in c.splitlines()
            status='UNSAT-verified' if ok else 'UNSAT-NOTVERIFIED'
        elif p.returncode==10:
            status='SAT'
            with open(a.log+'.SAT','a') as f: f.write(json.dumps({'line':line,'prof':pr,'out':p.stdout})+'\n')
        else: status=f'ERR{p.returncode}'
        h=sha(cnf)
        if not a.keep:
            os.remove(cnf)
            if os.path.exists(prf): os.remove(prf)
        res.append([pr,status,round(dt,2),h])
    return line,res
lines=[l.strip()[5:].strip() for l in open(a.hardfile) if l.startswith('hard ')]
lines=[l for l in lines if l not in done]
with ThreadPoolExecutor(a.jobs) as ex, open(a.log,'a') as log:
    for line,res in ex.map(solve,lines):
        log.write(json.dumps({'line':line,'res':res})+'\n'); log.flush()
