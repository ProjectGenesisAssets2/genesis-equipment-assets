import statistics as st,collections,json
from pathlib import Path
blocks=[]
for j in range(45):
    rows=json.loads(Path(f'valid073-{j}/valid073.json').read_text())
    assert len(rows)==4000
    for v in [0,1]:
        a=rows[2000*v:2000*(v+1)]
        assert all(r[0]==62000000+v*1000000+j*4000+i and r[1]==v for i,r in enumerate(a))
        assert set(r[3] for r in a)==set(range(j%9+2))
        blocks.extend((j%9+2,v,a[h:h+250]) for h in range(0,2000,250))
def report(bs):
    rows=sum(bs,[])
    def ci(p,cap=2000):
        f=lambda x:max(-cap,min(cap,x))
        d=[100*st.mean(f(r[6])-f(r[p]) for r in b) for b in bs]
        m=st.mean(d)
        e=2.023*st.stdev(d)/len(bs)**.5
        return [round(x,4) for x in (m,m-e,m+e)]
    edits=[r[-1][0] for r in rows if r[-1]]
    return dict(n=len(rows),delta=ci(4),memory=ci(5),clipped=ci(4,20),
     bb100=[round(100*st.mean(r[p] for r in rows),3) for p in (4,5,6)],
     decisions=sum(r[7] for r in rows),edits=len(edits),multi_limp=sum(e[3]>=2 for e in edits),layers=sum(e[4]>1 for e in edits),
     actions=collections.Counter(e[0]+'-'+str(e[1]) for e in edits),streets=collections.Counter(e[2] for e in edits),
     side=sum(r[9] for r in rows),allins=sum(r[10] for r in rows),fractional=sum(r[11] for r in rows),jams=sum(r[12] for r in rows),
     blocks=sum(r[13] for r in rows),better=sum(r[6]>r[4] for r in rows),worse=sum(r[6]<r[4] for r in rows))
for v in (0,1):
    for k in [*range(2,11),'all','large','multi']:
        d=report([b for n,u,b in blocks if v==u and (n==k or k=='all' or k=='large' and n>=6 or k=='multi' and n>=3)])
        print('REPORT073'+json.dumps([v,k,d]))
    for k in range(5):
        print('DEPTH073'+json.dumps([v,k,report([[r for r in b if r[2]==k] for n,u,b in blocks if v==u])]))
