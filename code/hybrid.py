# Decide the projections that the fast enumerator left unfinished, one SAT call per degree profile.
import sys, os, subprocess, argparse, itertools, json, time, hashlib
from concurrent.futures import ThreadPoolExecutor
ap=argparse.ArgumentParser()
ap.add_argument('k',type=int); ap.add_argument('t',type=int); ap.add_argument('hardfile')
ap.add_argument('--jobs',type=int,default=4); ap.add_argument('--alpha',type=int,default=1)
ap.add_argument('--work',default='/tmp/zk/sat'); ap.add_argument('--proof',action='store_true')
ap.add_argument('--log',required=True)
a=ap.parse_args()
k,t,al=a.k,a.t,a.alpha
W=163; m=20-k; T=W-7*k; E=T-8*m
os.makedirs(a.work,exist_ok=True)
def profiles(blocks):
    mdeg=[1+sum(b>>i&1 for b in blocks) for i in range(t)]
    if any(d<8 for d in mdeg): return mdeg,[]
    me=[d-8 for d in mdeg]; rem=E-sum(me)
    if rem<0: return mdeg,[]
    P=al*t+sum(me)
    out=[]
    def rec(left,extra,hi,acc):
        if left==0:
            if extra==0:
                Q=sum(e*e for e in me)+sum(e*e for e in acc)
                if al*T+8*E+Q<=18*P: out.append([8+e for e in acc])
            return
        for e in range(min(hi,extra,9),-1,-1):
            if e*left<extra: break
            rec(left-1,extra-e,e,acc+[e])
    rec(m-t,rem,9,[])
    return mdeg,out
def solve(line):
    blocks=list(map(int,line.split()))
    mdeg,profs=profiles(blocks)
    res=[]
    for pr in profs:
        tag=hashlib.sha1((line+'|'+','.join(map(str,pr))+f'|{k}|{t}').encode()).hexdigest()[:16]
        cnf=f'{a.work}/{tag}.cnf'
        subprocess.run([sys.executable,'/tmp/zk/scripts/gen3.py',str(k),str(t),line,','.join(map(str,pr)),'--alpha',str(al),'-o',cnf],check=True,capture_output=True)
        st=time.time()
        cmd=['/tmp/tools/cadical','-q',cnf]
        if a.proof: cmd.append(f'{a.work}/{tag}.drat')
        p=subprocess.run(cmd,capture_output=True,text=True)
        dt=time.time()-st
        status='UNSAT' if p.returncode==20 else ('SAT' if p.returncode==10 else f'ERR{p.returncode}')
        if status=='SAT':
            with open(a.log+'.SAT','a') as f: f.write(line+'|'+str(pr)+'\n'+p.stdout+'\n')
        if not a.proof: os.remove(cnf)
        res.append((pr,status,round(dt,1),tag))
    return line,res
lines=[l.strip()[5:] for l in open(a.hardfile) if l.startswith('hard ')]
with ThreadPoolExecutor(a.jobs) as ex, open(a.log,'a') as log:
    for line,res in ex.map(solve,lines):
        log.write(json.dumps({'line':line,'res':res})+'\n'); log.flush()
