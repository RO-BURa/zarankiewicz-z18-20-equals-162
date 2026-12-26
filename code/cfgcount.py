import itertools, sys
k=int(sys.argv[1])
types=sorted(range(1<<k),key=lambda t:(-bin(t).count('1'),t))
trip=[ (1<<a)|(1<<b)|(1<<c) for a,b,c in itertools.combinations(range(k),3)]
perms=list(itertools.permutations(range(k)))
def pt(t,p): return sum(1<<p[i] for i in range(k) if t>>i&1)
seen=set(); cnt=0
def canon(ms):
    best=None
    for p in perms:
        v=tuple(sorted((pt(t,p) for t in ms)))
        if best is None or v<best: best=v
    return best
def rec(start,rows,colsum,tc):
    global cnt
    if len(rows)==18:
        if all(c==7 for c in colsum):
            c=canon(rows)
            if c not in seen: seen.add(c)
        return
    left=18-len(rows)
    # feasibility: each column needs 7-colsum <= left
    if any(7-c>left for c in colsum): return
    for i in range(start,len(types)):
        t=types[i]
        ok=True
        for b in range(k):
            if t>>b&1 and colsum[b]>=7: ok=False;break
        if not ok: continue
        ntc=list(tc)
        for j,tr in enumerate(trip):
            if t&tr==tr:
                ntc[j]+=1
                if ntc[j]>2: ok=False;break
        if not ok: continue
        cs=[colsum[b]+(t>>b&1) for b in range(k)]
        # remaining capacity: types after i have popcount <= popcount(t); need sum(7-cs) <= left-1 times popcount(t)
        if sum(7-c for c in cs) > (left-1)*bin(t).count('1'): continue
        rec(i,rows+[t],cs,ntc)
rec(0,[],[0]*k,[0]*len(trip))
print(k,len(seen))
