import sys, subprocess, itertools
rows=[l.strip() for l in open('/tmp/dl_zk/zarankiewicz-numbers/z20-k33/witness-180.txt') if l.strip()]
M=[[int(ch) for ch in r if ch in '01'] for r in rows][2:]
assert len(M)==18 and all(len(r)==20 for r in M) and sum(map(sum,M))==162
cdeg=[sum(M[r][c] for r in range(18)) for c in range(20)]
print('col degrees',sorted(cdeg))
sev=[c for c in range(20) if cdeg[c]==7]; core=[c for c in range(20) if cdeg[c]>=8]
k=len(sev); e={c:cdeg[c]-8 for c in core}
score=[sum(M[r][c]*(1+e[c]) for c in core) for r in range(18)]
r0=max(range(18),key=lambda r:score[r]); P=score[r0]
mc=[c for c in core if M[r0][c]]; t=len(mc)
others=[r for r in range(18) if r!=r0]
blocks=sorted(sum(1<<i for i,c in enumerate(mc) if M[r][c]) for r in others)
rest=sorted([cdeg[c] for c in core if c not in mc],reverse=True)
print('k',k,'t',t,'P',P,'blocks',blocks,'rest',rest)
cnf='/tmp/zk/control.cnf'
subprocess.run([sys.executable,'/tmp/zk/scripts/gen3.py',str(k),str(t),' '.join(map(str,blocks)),','.join(map(str,rest)),'--W','162','-o',cnf],check=True)
p=subprocess.run(['/tmp/tools/cadical','-q',cnf],capture_output=True,text=True)
print('result',p.returncode)
