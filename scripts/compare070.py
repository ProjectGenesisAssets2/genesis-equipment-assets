from pathlib import Path
import statistics as st,json
blocks=[json.loads(Path(f'isolate070-{j}/isolate070.json').read_text()) for j in range(40)]
assert all(len(b)==2000 for b in blocks)
assert {r[0] for b in blocks for r in b}==set(range(35000000,35080000))
def ci(d):
    m=st.mean(d)
    e=2.0227*st.stdev(d)/len(d)**.5
    return [round(x,4) for x in (m,m-e,m+e)]
for t in (2,3):
    bs=[[r for r in b if r[1]==t] for b in blocks]
    for idx,name in enumerate(('066','pre','post','070'),3):
        def diff(a,b):return ci([100*st.mean(r[a][0]-r[b][0] for r in block) for block in bs])
        rows=sum(bs,[])
        assert len(rows)==40000 and sum(r[2] for r in rows)==20000
        g=dict(n=len(rows),delta=diff(idx,3),vs_post=diff(idx,5),vs_pre=diff(idx,4),bb100=100*st.mean(r[idx][0] for r in rows),changes=sum(bool(r[idx][3]) for r in rows))
        print('ISOLATE070'+json.dumps([t,name,g]))