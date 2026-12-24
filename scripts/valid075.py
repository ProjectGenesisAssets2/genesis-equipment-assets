from train074 import *
from dolly075 import Dolly075
rows=[]
for variant in range(2):
    a=Dolly075(n,'075')
    d=Dolly074(n,'074')
    b=Dolly073(n,'073')
    c=Frozen(n,'rc')
    for h in range(2000):
        i=66000000+variant*8000000+shard*4000+h
        stacks,ids,pattern=layout(h,shard+5000+variant*150)
        if h%25==0:g=game(stacks)
        if h%250==0:
            assert not set(ids)&set(a.memo)
            diverged=False
        if h%100==0:
            snap=json.loads(json.dumps(a.snapshot()))
            a=Dolly075(n,'075',snap)
            assert snap==a.snapshot()
        old=run(i,d,stacks,g,ids)
        prev=run(i,b,stacks,g,ids)
        rc=run(i,c,stacks,g,ids)
        v=run(i,a,stacks,g,ids)
        if a.change:
            assert a.change[3]>=3 and n>=3 and a.change[2]!=3
            diverged=True
        if not diverged:assert v==prev
        assert set(a.memo)==set(ids)-{'D'}
        rows.append([i,variant,pattern,ids.index('D'),prev[0],rc[0],*v[:8],a.change,old[0],a.veto])
Path('valid075.json').write_text(json.dumps(rows))
