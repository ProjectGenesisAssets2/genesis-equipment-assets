from pathlib import Path
import json,statistics as st,collections
data=collections.defaultdict(list)
seen=set()
jams=collections.Counter()
profiles=(0,1,5,10,11,12)
for j in range(20):
    for i,t,k,opts,v in json.loads(Path(f'train069-{j}/train069.json').read_text()):
        assert 19000000+j*10000<=i<19000000+(j+1)*10000 and (i,k) not in seen
        seen.add((i,k))
        if '.jam.' in k:jams[k]+=1
        for a,u in opts.items():
            data[k,a].append((j,t,u-v,max(-20,min(20,u))-max(-20,min(20,v))))
def score(r):
    m=st.mean(x[2] for x in r)
    se=(20/19*sum(sum(x[2]-m for x in r if x[0]==j)**2 for j in range(20)))**.5/len(r)
    mc=st.mean(x[3] for x in r)
    prof=[st.mean(x[2] for x in r if x[1]==t) for t in profiles if sum(x[1]==t for x in r)>=15]
    return [len(r),m,m-3.5*se,mc,len(prof),sum(x>0 for x in prof)]
table={}
winners={}
for (k,a),r in sorted(data.items()):
    if len(r)<120:continue
    n,m,lo,mc,p,u=score(r)
    if lo>0 and mc>0 and p>=3 and u>=max(3,.6*p) and lo>winners.get(k,[0,0,0])[2]:
        table[k]=a
        winners[k]=[n,m,lo,mc,p,u]
out=dict(hands=200000,eligible=len(set(i for i,k in seen)),evaluated=len(seen),alternatives=sum(map(len,data.values())),jams=jams,alt_jam=sum(len(r) for (k,a),r in data.items() if a=='jam'),tested=sum(len(r)>=120 for r in data.values()),policy=table,scores=winners)
print('FIT069'+json.dumps(out))
