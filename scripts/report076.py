import json,math
from statistics import mean,stdev
from collections import defaultdict,Counter
from pathlib import Path
groups=defaultdict(list)
seen=set()
def cap(v):return max(-20,min(20,v))
for j in range(45):
    n=2+j%9
    rows=json.loads(Path(f'valid076-{j}/valid076.json').read_text())
    assert len(rows)==5000
    for z,r in enumerate(rows):
        i,t=r[:2]
        assert i not in seen and t==z//2500 and i==56000000+26000000*t+j*4000+z%2500
        seen.add(i)
        groups[t,str(n)].append(r)
        if n>=3:groups[t,'3-10'].append(r)
        if n>=6:groups[t,'6-10'].append(r)
assert len(seen)==225000
for (t,label),rows in groups.items():
    def effect(idx,fn=float):
        d=defaultdict(list)
        for r in rows:d[r[0]//250].append(fn(r[6])-fn(r[idx]))
        assert all(len(x)==250 for x in d.values())
        z=[100*mean(v) for v in d.values()]
        m=mean(z)
        hw=2.023*stdev(z)/math.sqrt(len(z))
        return [round(x,4) for x in (m,m-hw,m+hw)]
    dif=sorted(r[6]-r[4] for r in rows)
    k=max(1,len(rows)//1000)
    result=dict(hands=len(rows),delta075=effect(15),cap075=effect(15,cap),edits=sum(r[16] is not None for r in rows),delta073=effect(4),delta040=effect(5),cap20=effect(4,cap),
        dropBest=round(100*sum(dif[:-k])/(len(dif)-k),4),
        changes=Counter(r[14][1][0] for r in rows if r[14]),
        rules=Counter(r[14][1] for r in rows if r[14]),
        decisions=sum(r[7] for r in rows),side=sum(r[9] for r in rows),
        multi=sum(r[10] for r in rows),jams=sum(r[12] for r in rows),
        saved075=round(sum(min(0,r[6])-min(0,r[15]) for r in rows)*100/len(rows),4),win075=round(sum(max(0,r[6])-max(0,r[15]) for r in rows)*100/len(rows),4),grossWin=round(sum(max(0,r[6])-max(0,r[4]) for r in rows)*100/len(rows),4),
        lossSaved=round(sum(min(0,r[6])-min(0,r[4]) for r in rows)*100/len(rows),4))
    print('REPORT076'+json.dumps([t,label,result]))
