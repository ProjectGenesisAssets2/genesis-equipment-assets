import json,statistics as st,collections
from pathlib import Path
blocks=[json.loads(Path(f'valid070-{j}/valid070.json').read_text()) for j in range(40)]
assert all(len(b)==3000 for b in blocks)
assert {r[0] for b in blocks for r in b}==set(range(31000000,31120000))
def ci(d):
    m=st.mean(d)
    e=2.0227*st.stdev(d)/len(d)**.5
    return [round(x,4) for x in (m,m-e,m+e)]
def clip(x):return min(20,max(-20,x))
for t in ('six',2,3,6,13,14,15,40):
    bs=[[r for r in b if (t=='six' and r[1]!=40) or r[1]==t] for b in blocks]
    rows=sum(bs,[])
    for idx,name in enumerate(('066','069','flop','turn','070'),3):
        def changes(other,fn):
            return [100*st.mean(fn(r[idx][0])-fn(r[other][0]) for r in b) for b in bs]
        d=changes(3,float)
        data=[r[idx] for r in rows]
        g=dict(n=len(rows),bb100=round(100*st.mean(x[0] for x in data),4),delta=ci(d),clipped=ci(changes(3,clip)),vs069=ci(changes(4,float)),
            positive=sum(x>0 for x in d),jam=sum(x[1] for x in data),full_wins=sum(x[0]==200 for x in data),full_losses=sum(x[0]==-200 for x in data),
            reached_river=sum(x[2]!=None for x in data),river_paid=round(st.mean(x[2] for x in data if x[2]!=None),3),
            changes=sum(bool(x[3]) for x in data))
        if name=='070':
            g['street']=collections.Counter(x[3][0][0] for x in data if x[3])
            if t=='six':
                for k,n in collections.Counter(x[3][0] for x in data if x[3]).items():
                    print('COUNT070'+json.dumps([k,n]))
        print('RESULT070'+json.dumps([t,name,g]))
