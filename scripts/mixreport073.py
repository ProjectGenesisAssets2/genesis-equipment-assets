from pathlib import Path
import json,statistics as st
blocks=[]
for j in range(45):
    a=json.loads(Path(f'mix073-{j}/mix073.json').read_text())
    assert len(a)==2000 and all(r[0]==64000000+j*2000+i for i,r in enumerate(a))
    assert set(r[1] for r in a)==set(range(j%9+2))
    blocks.extend((j%9+2,i%500,a[i:i+250]) for i in range(0,2000,250))
for k in [*range(2,11),'all','large','multi','changing-large','fixed-large']:
    bs=[b for n,x,b in blocks if k=='all' or n==k or k=='large' and n>=6 or k=='multi' and n>=3 or k=='changing-large' and n>=6 and x or k=='fixed-large' and n>=6 and not x]
    rows=sum(bs,[])
    def ci(i,j):
        d=[100*st.mean(r[2][i]-r[2][j] for r in b) for b in bs]
        m=st.mean(d)
        e=2.1*st.stdev(d)/len(bs)**.5
        return [round(x,4) for x in (m,m-e,m+e)]
    print('MIX073'+json.dumps([k,dict(n=len(rows),vsRC=ci(1,0),shortRC=ci(2,0),coldRC=ci(3,0),longCold=ci(1,3),shortLong=ci(2,1),edits=sum(r[3][1] for r in rows),side=sum(r[4] for r in rows),layers=sum(bool(r[5]) and r[5][0][4]>1 for r in rows))]))
