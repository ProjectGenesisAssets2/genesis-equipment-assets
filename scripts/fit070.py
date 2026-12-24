from pathlib import Path
import json,statistics as st,collections
data=collections.defaultdict(list)
seen=set()
streets=collections.Counter()
jams=collections.Counter()
profiles=(0,1,5,10,11,12)
for j in range(40):
    for i,t,k,opts,v in json.loads(Path(f'train070-{j}/train070.json').read_text()):
        assert 30000000+j*5000<=i<30000000+(j+1)*5000 and (i,k) not in seen
        seen.add((i,k))
        streets[k[0]]+=1
        if '.jam.' in k:jams[k]+=1
        for a,u in opts.items():
            data[k,a].append((j,t,u-v,max(-20,min(20,u))-max(-20,min(20,v))))
def score(r):
    m=st.mean(x[2] for x in r)
    se=(40/39*sum(sum(x[2]-m for x in r if x[0]==j)**2 for j in range(40)))**.5/len(r)
    mc=st.mean(x[3] for x in r)
    prof=[st.mean(x[2] for x in r if x[1]==t) for t in profiles if sum(x[1]==t for x in r)>=15]
    return [len(r),m,m-3.8*se,mc,len(prof),sum(x>0 for x in prof)]
table={}
winners={}
for (k,a),r in sorted(data.items()):
    if len(r)<120:continue
    n,m,lo,mc,p,u=score(r)
    if lo>0 and mc>0 and p>=3 and u>=max(3,.6*p) and lo>winners.get(k,[0,0,0])[2]:
        table[k]=a
        winners[k]=[n,m,lo,mc,p,u]
out=dict(hands=200000,eligible=len(set(i for i,k in seen)),evaluated=len(seen),alternatives=sum(map(len,data.values())),streets=streets,tested=sum(len(r)>=120 for r in data.values()),policy=table,scores=winners)
print('FIT070'+json.dumps({k:v for k,v in out.items() if k not in ('policy','scores')}))
for k,v in table.items():print('RULE070'+json.dumps([k,v,winners[k]]))
