from pathlib import Path
import json,statistics as st
blocks=[json.loads(Path(f'valid068-{j}/valid068.json').read_text()) for j in range(20)]
assert all(len(b)==5000 for b in blocks)
assert {r[0] for b in blocks for r in b}==set(range(18000000,18100000))
def ci(vals):
    m=st.mean(vals)
    err=2.093*st.stdev(vals)/len(vals)**.5
    return [round(x,4) for x in (m,m-err,m+err)]
out={}
for t in ('all',2,3,6,13,14,15):
    bs=[[r for r in b if t=='all' or r[1]==t] for b in blocks]
    rows=sum(bs,[])
    obs=[r[-1] for r in rows if r[-1] and r[-1][0]==3 and r[-1][1]>=6]
    def brier(i):return round(st.mean((x[i]-x[5])**2 for x in obs),6)
    changes=[x for x in obs if x[6]]
    def effect(f):return ci([100*st.mean(f(r) for r in b) for b in bs])
    g=dict(n=len(rows),delta=effect(lambda r:r[3]-r[2]),baseline_bb=sum(r[2] for r in rows),candidate_bb=sum(r[3] for r in rows),
        first_calls=sum(r[4] is not None for r in rows),fold_all_delta=effect(lambda r:r[4] or 0),
        reviewed=len(obs),brier=[brier(i) for i in (2,3,4)],extra_folds=sum(x[6]==1 for x in changes),
        extra_calls=sum(x[6]==-1 for x in changes),direct_gain_bb=sum(x[7] for x in changes if x[7]>0),
        direct_loss_bb=-sum(x[7] for x in changes if x[7]<0))
    out[t]=g
    print('REPORT068'+json.dumps([t,g]))
