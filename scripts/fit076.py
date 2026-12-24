from collections import defaultdict,Counter
from statistics import mean
from pathlib import Path
import math,json
groups=defaultdict(list)
seen=set()
for j in range(45):
    if j%9==0:continue
    for i,step,k,d,extra,cost,q,price in json.loads(Path(f'train076-{j}/train076.json').read_text()):
        assert (i,step) not in seen and (i%1000000)//5000==j
        seen.add((i,step))
        groups[k].append((i,d,extra,cost))
rules={}
stats={}
for k,rows in sorted(groups.items()):
    m=int(k.split('.')[1])
    N=len(rows)
    sign=1-2*m
    raw=[sign*d for i,d,e,c in rows]
    capped=[max(-20,min(20,x)) for x in raw]
    def score(vals):
        u=mean(vals)
        clusters=Counter()
        for (i,*_),v in zip(rows,vals):clusters[i//250]+=v-u
        return u,math.sqrt(sum(x*x for x in clusters.values()))/N
    r,s=score(raw)
    t,h=score(capped)
    sub=[[d for (i,*_),d in zip(rows,raw) if (i>=80000000)==bool(z)] for z in range(2)]
    stats[k]=[N,r,s,t,h,mean(x[2] for x in rows),mean(x[3] for x in rows),*[mean(x) if x else None for x in sub]]
    if N>=160 and all(len(x)>=45 and mean(x)>0 for x in sub) and r>1.65*s and t>3*h:rules[k]=1-m
print('FIT076'+json.dumps(dict(policy=rules,decisions=len(seen),stats=stats)))
