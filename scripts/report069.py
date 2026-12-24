from pathlib import Path
import json,statistics as st,collections
blocks=[json.loads(Path(f'valid069-{j}/valid069.json').read_text()) for j in range(20)]
assert all(len(b)==6000 for b in blocks)
assert {r[0] for b in blocks for r in b}==set(range(20000000,20120000))
def ci(vals):
    m=st.mean(vals)
    err=2.093*st.stdev(vals)/len(vals)**.5
    return [round(x,4) for x in (m,m-err,m+err)]
for t in ('six',2,3,6,13,14,15,40):
    bs=[[r for r in b if (t=='six' and r[1]!=40) or r[1]==t] for b in blocks]
    rows=sum(bs,[])
    def effect(f):return ci([100*st.mean(f(r) for r in b) for b in bs])
    def clip(x):return max(-20,min(20,x))
    g=dict(n=len(rows),delta=effect(lambda r:r[5]-r[3]),clipped=effect(lambda r:clip(r[5])-clip(r[3])),
        bb100=[100*st.mean(r[i] for r in rows) for i in (3,5)],changes=sum(bool(r[-1]) for r in rows),
        jam_count=[sum(r[i] for r in rows) for i in (4,6)],jam_net_bb=[sum(r[i-1] for r in rows if r[i]) for i in (4,6)],
        full_wins=[sum(r[i]==200 for r in rows) for i in (3,5)],full_losses=[sum(r[i]==-200 for r in rows) for i in (3,5)],
        positive_blocks=sum(sum(r[5]-r[3] for r in b)>0 for b in bs),by_rule=collections.Counter(r[-1][0] for r in rows if r[-1]))
    print('REPORT069'+json.dumps([t,g]))
