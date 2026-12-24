"""Aggregate fixed direct comparison without selecting a policy."""
import json,math
from pathlib import Path
from collections import defaultdict
from statistics import mean,stdev
groups=defaultdict(list)
seen=set()
for p in sorted(Path('.').glob('direct076-*/direct076.json')):
    d=json.loads(p.read_text());j=d['shard'];n=d['n'];reg=d['regime'];opp=d['rival']
    assert j not in seen and n==2+j%9 and reg==j//9%2 and opp==('075' if j//9<2 else '040')
    seen.add(j)
    rows=d['rows'];assert len(rows)==500
    for h,(i,a,b,x,y) in enumerate(rows):
        assert i==94000000+j*2000+h and a!=b
    for label in [str(n),'3-10']+(['6-10'] if n>=6 else []):
        groups[opp,reg,label].append(rows)
assert seen=={j for j in range(36) if j%9}
out=[]
for (opp,reg,label),shards in sorted(groups.items()):
    pairs=[r for rows in shards for r in rows]
    # Difference between each candidate's average returns on mirrored deals.
    delta=lambda r: (r[3][0]+r[4][0]-r[3][1]-r[4][1])/2
    # 250-deal blocks preserve dependencies from shared adaptive table memory.
    z=[100*mean(delta(r) for r in rows[i:i+250]) for rows in shards for i in (0,250)]
    m=mean(z)
    t={2:12.706,10:2.262,16:2.131}[len(z)]
    hw=t*stdev(z)/math.sqrt(len(z))
    out.append(dict(rival=opp,regime=reg,seats=label,pairs=len(pairs),hands=2*len(pairs),bb100_076=100*mean((r[3][0]+r[4][0])/2 for r in pairs),bb100_rival=100*mean((r[3][1]+r[4][1])/2 for r in pairs),delta_bb100=m,ci95=[m-hw,m+hw],edits=sum(r[3][2]+r[4][2] for r in pairs)))
print('DIRECT076'+json.dumps(out))
Path('summary-direct076.json').write_text(json.dumps(out,indent=2))
