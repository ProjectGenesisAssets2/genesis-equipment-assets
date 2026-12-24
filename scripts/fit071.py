import json,statistics as st
from pathlib import Path
plans=[(32,8,.50,.40,True),(48,12,.67,.25,True),(32,8,.50,.40,False),(48,12,.67,.25,False),(20,6,.76,.20,False)]
blocks=[json.loads(Path(f'train071-{j}/train071.json').read_text()) for j in range(40)]
assert all(len(b)==5000 for b in blocks)
assert {r[0] for b in blocks for r in b}==set(range(40000000,40200000))
def clip(v):return max(-20,min(20,v))
def delta(a,group,fn):
    def use(r):
        return group=='all' or (group=='switch' and r[2]>=3) or (group=='mixed' and r[1] in (0,1,4))
    means=[100*st.mean(fn(r[4][a])-fn(r[4][0]) for r in b if use(r)) for b in blocks if any(use(r) for r in b)]
    v=st.mean(means)
    return [round(v,5),round(v-2.03*st.stdev(means)/len(means)**.5,5)]
summary=[]
for a in range(1,7):
    raw=delta(a,'all',float)
    trimmed=delta(a,'all',clip)
    mixed=delta(a,'mixed',float)
    shift=delta(a,'switch',float)
    score=raw[1]+min(0,mixed[1]+5)+min(0,shift[1])+min(0,trimmed[1])*2
    summary.append(dict(arm=a,raw=raw,clipped=trimmed,mixed=mixed,shift=shift,score=score,active=sum(r[5][a] for b in blocks for r in b)))
best=max(summary[1:],key=lambda d:d['score'])
print('FIT071'+json.dumps(dict(results=summary,chosen=best['arm'],params=plans[best['arm']-2])))
