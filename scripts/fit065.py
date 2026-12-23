import json,statistics as st,collections
from pathlib import Path
data=collections.defaultdict(list)
ids=set()
for j in range(16):
    for i,t,k,opts,base in json.loads(Path(f'train065-{j}/train065.json').read_text()):
        assert i not in ids and 12000000+j*5000<=i<12000000+(j+1)*5000
        ids.add(i)
        for action,v in opts.items():
            data[k,action].append((j,t,v-base,max(-20,min(20,v))-max(-20,min(20,base))))
def score(rows,col):
    m=st.mean(x[col] for x in rows)
    se=(sum(sum(x[col]-m for x in rows if x[0]==j)**2 for j in range(16))*16/15)**.5/len(rows)
    return m,m-2.2*se
policy={};bounds={};info={}
for (k,action),rows in sorted(data.items()):
    if len(rows)<100:continue
    m,lo=score(rows,2)
    mc,lc=score(rows,3)
    profiles=[st.mean(x[2] for x in rows if x[1]==t) for t in (0,1,4,5,6) if sum(x[1]==t for x in rows)>=15]
    info[k+'/'+action]=[len(rows),m,lo,mc,lc,profiles]
    if lo>bounds.get(k,0) and mc>=0 and len(profiles)>=3 and sum(p>0 for p in profiles)>=3:
        policy[k]=action
        bounds[k]=lo
print(len(ids),sum(map(len,data.values())),len(policy))
for k,a in policy.items():print(k,a,info[k+'/'+a])
Path('policy065.json').write_text(json.dumps(policy,indent=2))
Path('fit065.json').write_text(json.dumps(dict(eligible=len(ids),alternatives=sum(map(len,data.values())),selected={k+'/'+a:info[k+'/'+a] for k,a in policy.items()}),indent=2))

