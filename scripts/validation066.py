import json,statistics as st
from pathlib import Path
blocks=[json.loads(Path(f'verify066-{j}/verify066.json').read_text()) for j in range(16)]
assert all(len(b)==6000 for b in blocks)
assert {r[0] for b in blocks for r in b}==set(range(15000000,15096000))
out={}
for t in (2,3,6,13,14,15,'all'):
    bs=[[r for r in b if t=='all' or r[1]==t] for b in blocks]
    d=[100*st.mean(r[3]-r[2] for r in b) for b in bs]
    m=st.mean(d)
    e=2.13145*st.stdev(d)/4
    rows=sum(bs,[])
    obs=[r[-1] for r in rows if r[-1]]
    folds=[r[3]-r[-1][3] for r in rows if r[-1] and r[-1][4]]
    def brier(j):return st.mean((x[j]-(.5 if x[3]==0 else float(x[3]>0)))**2 for x in obs)
    out[t]=dict(n=len(rows),delta_bb100=m,ci95=[m-e,m+e],observations=len(obs),brier=[brier(0),brier(1)],
                folds=len(folds),avoided=sum(x>0 for x in folds),saved_bb=sum(x for x in folds if x>0),
                forgone_bb=-sum(x for x in folds if x<0),net_fold_bb=sum(folds))
    print(t,out[t])
Path('validation066.json').write_text(json.dumps(out,indent=2))

