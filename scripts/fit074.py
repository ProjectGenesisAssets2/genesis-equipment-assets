from collections import defaultdict,Counter
from statistics import mean
import json,math
from pathlib import Path
def cap(x):return min(20,max(-20,x))
data=defaultdict(list)
seen=set()
streets=Counter()
for j in range(45):
    if j%9==0:continue
    for i,step,k,v,vals in json.loads(Path(f'train074-{j}/train074.json').read_text()):
        assert (i-70000000)//5000==j and (i,step) not in seen
        seen.add((i,step))
        streets[k[0]]+=1
        for a,u in vals.items():
            data[k,int(a)].append((i//250,2+j%9,u-v,cap(u)-cap(v)))
rules={}
scores={}
for (k,a),rows in sorted(data.items()):
    N=len(rows)
    if N<150:continue
    raw=mean(x[2] for x in rows)
    m=mean(x[3] for x in rows)
    blocks=Counter()
    sizes=defaultdict(list)
    for b,n,d,t in rows:
        blocks[b]+=t-m
        sizes[n].append(t)
    se=math.sqrt(sum(v*v for v in blocks.values()))/N
    good=sum(len(v)>=10 and mean(v)>0 for v in sizes.values())
    lower=m-3.2*se
    scores[k+'.'+str(a)]=[N,len(blocks),good,raw,m,se,lower]
    if raw>0 and lower>0 and good>=3 and len(blocks)>=30 and lower>rules.get(k,(0,))[0]:rules[k]=(lower,a)
out=dict(policy={k:v[1] for k,v in rules.items()},hands=200000,streets=streets,alternatives=sum(map(len,data.values())),tested=len(data),scores=scores)
print('FIT074'+json.dumps(out))
