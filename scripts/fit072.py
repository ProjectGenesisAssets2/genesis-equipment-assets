from pathlib import Path
import json,collections,statistics as st
data=collections.defaultdict(list)
seen=set()
counts=collections.Counter()
for j in range(45):
    for i,n,key,v,alt in json.loads(Path(f'train072-{j}/train072.json').read_text()):
        assert n==2+j%9 and 50000000+2000*j<=i<50000000+2000*(j+1) and i not in seen
        seen.add(i)
        counts[n]+=1
        for a,u in alt.items():
            for tag in (key,'any.'+key.split('.',1)[1]):
                data[tag,int(a)].append((i//250,n,u-v,max(-20,min(20,u))-max(-20,min(20,v))))
best={}
def score(rows):
    m=st.mean(x[2] for x in rows)
    by=collections.defaultdict(float)
    for j,n,d,c in rows:by[j]+=d-m
    err=(sum(v*v for v in by.values())*len(by)/max(1,len(by)-1))**.5/len(rows)
    return [len(rows),m,m-3.2*err,st.mean(x[3] for x in rows),len(by)]
for (k,a),rows in data.items():
    if len(rows)<100:continue
    r=score(rows)
    if r[2]>0 and r[3]>0 and r[4]>=12 and (k not in best or best[k][1][2]<r[2]):
        best[k]=[a,r]
print('FIT072'+json.dumps(dict(n=len(seen),counts=counts,alternatives=sum(len(v) for (k,a),v in data.items() if not k.startswith('any.')),tested=sum(len(r)>=100 for r in data.values()))))
for k,v in sorted(best.items()):print('RULE072'+json.dumps([k,*v]))