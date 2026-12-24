from pathlib import Path
import json,statistics as st,collections
blocks=[]
for j in range(45):
    a=json.loads(Path(f'valid072-{j}/valid072.json').read_text())
    assert len(a)==2000 and all(r[0]==53000000+j*2000+i for i,r in enumerate(a))
    assert set(x[2] for x in a)==set(range(2+j%9))
    assert all(sum(r[1]==k for r in a)==400 for k in range(5))
    blocks.extend((2+j%9,a[i:i+250]) for i in range(0,2000,250))
def report(bs):
    rows=sum(bs,[])
    def ci(p,clip=200):
        f=lambda v:max(-clip,min(clip,v))
        d=[100*st.mean(f(r[5])-f(r[p]) for r in b) for b in bs]
        m=st.mean(d)
        e=2.023*st.stdev(d)/len(bs)**.5
        return [round(x,4) for x in (m,m-e,m+e)]
    return dict(n=len(rows),bb100=[round(100*st.mean(r[i] for r in rows),3) for i in [3,4,5]],delta=ci(3,2000),vs_pool=ci(4,2000),uncapped=ci(3,2000),clipped=ci(3,20),decisions=sum(r[6] for r in rows),edits=sum(r[7] for r in rows),side=sum(r[8] for r in rows),multi=sum(r[9] for r in rows),fractional=sum(r[10] for r in rows),jams=sum(r[11] for r in rows),blocked=sum(r[13] for r in rows),won=sum(r[5]>r[3] for r in rows),lost=sum(r[5]<r[3] for r in rows))
for k in [*range(2,11),'all','multi']:
    print('RESULT072'+json.dumps([k,report([b for n,b in blocks if n==k or k=='all' or k=='multi' and n>=3])]))
for k in range(5):
    print('DEPTH072'+json.dumps([k,report([[r for r in b if r[1]==k] for n,b in blocks])]))
