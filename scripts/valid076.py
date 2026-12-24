from train076 import *
from dolly075 import Dolly075
rows=[]
for variant in range(2):
    a=Dolly076(n,'076')
    d=Dolly075(n,'075')
    b=Dolly073(n,'073')
    c=Frozen(n,'rc')
    for h in range(2500):
        i=56000000+variant*26000000+shard*4000+h
        stacks,ids,pattern=layout(h,shard+7100+variant*150)
        if h%25==0:g=game(stacks)
        if h%250==0:
            assert not set(ids)&set(a.memo)
            diverged=False
        if h%100==0:
            snap=json.loads(json.dumps(a.snapshot()))
            a=Dolly076(n,'076',snap)
            assert snap==a.snapshot()
        old=run(i,d,stacks,g,ids)
        prev=run(i,b,stacks,g,ids)
        rc=run(i,c,stacks,g,ids)
        v=run(i,a,stacks,g,ids)
        if a.edit076:
            assert n>=3 and a.edit076[1] in (0,1)
            diverged=True
        if a.change:
            assert a.change[3]>=3 and n>=3 and a.change[2]!=3
            diverged=True
        if not diverged:assert v==prev
        assert set(a.memo)==set(ids)-{'D'}
        rows.append([i,variant,pattern,ids.index('D'),prev[0],rc[0],*v[:8],a.change,old[0],a.edit076])
Path('valid076.json').write_text(json.dumps(rows))
