import random, itertools, json, sys
k=int(sys.argv[1]); seed=int(sys.argv[2]); random.seed(seed)
while True:
    cols=[set(random.sample(range(18),7)) for _ in range(k)]
    ok=all(len(cols[a]&cols[b]&cols[c])<=2 for a,b,c in itertools.combinations(range(k),3))
    if ok: break
rows=[sorted(c for c in range(k) if r in cols[c]) for r in range(18)]
rows.sort(key=lambda s:(-len(s),s))
print(json.dumps(rows))
