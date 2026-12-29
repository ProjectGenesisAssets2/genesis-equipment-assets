from ev_host import *
from dolly_ev import DollyEV,Downside,weights
import csv
from collections import Counter

regime=('stable','changing','unseen')[shard//9]
classes={'ev':Downside,'original':DollyEV,'076':Dolly076,'final':DollyFinal,'context':ContextFinal}
rows=[]
for block in range(12):
    # Fresh agents for each independent block. No tuning between blocks.
    arms={k:cls(n,'paired') for k,cls in classes.items()}
    for j in range(250):
        h=250*block+j
        i=2100000000+10000*shard+h
        stacks,ids,pattern=layout(h,shard+61000)
        if j%25==0:g=fullgame(stacks)
        bundle=[]
        for name,a in arms.items():
            res=run(i,a,stacks,g,ids,regime)
            edits=[r for r in getattr(a,'risk',[]) if r['reason']!='unchanged']
            assert a.seat is None and a.count==j+1
            if name in ('ev','original'):
                assert len(edits)<=1
                assert len(a.risk)==res['decisions']
            bundle.append(dict(deal=i,arm=name,regime=regime,n=n,block=block,pattern=pattern,
                               changes=len(edits),first=edits[0]['street'] if edits else -1,**res))
        assert len({(r['deck'],r['seat'],r['depth']) for r in bundle})==1
        rows.extend(bundle)
    print('block',block,len(rows),flush=True)
with open(f'panel-{shard}.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader();w.writerows(rows)
print('PANEL',regime,n,{k:round(100*statistics.mean(r['bb'] for r in rows if r['arm']==k),2) for k in arms})
