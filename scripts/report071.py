from pathlib import Path
import json,statistics as st
blocks=[json.loads(Path(f'valid071-{j}/valid071.json').read_text()) for j in range(40)]
assert all(len(b)==5000 for b in blocks)
assert {r[0] for b in blocks for r in b}==set(range(42000000,42200000))
def clip(x):return max(-20,min(20,x))
for key in ('stable','200','1000','switch','rc',2,3,6,13,14,15,'early','late'):
    def take(r):
        stable=r[2] in ('200','1000')
        if key=='stable':return stable
        if key in ('early','late'):return r[2]=='switch' and r[3]>=200 and (r[3]%200<50 if key=='early' else r[3]%200>=150)
        return r[2]==key or (stable and r[1]==key)
    bs=[[r for r in b if take(r)] for b in blocks]
    bs=[b for b in bs if b]
    rows=sum(bs,[])
    assert sum(r[4] for r in rows)*2==len(rows)
    def ci(a,b,f=float):
        diff=lambda r:f(r[5][a])-f(r[5][b])
        m=100*st.mean(diff(r) for r in rows)
        err=100*(len(bs)/(len(bs)-1)*sum(sum(diff(r)-m/100 for r in block)**2 for block in bs))**.5/len(rows)
        return [round(x,4) for x in (m,m-2.1*err,m+2.1*err)]
    result=dict(n=len(rows),blocks=len(bs),bb100=[round(100*st.mean(r[5][a] for r in rows),4) for a in range(4)],
        d66=ci(2,0),d70=ci(2,1),dOff=ci(2,3),clipped=ci(2,0,clip),positive=sum(sum(r[5][2]-r[5][0] for r in b)>0 for b in bs),
        active=sum(r[6] for r in rows),preflop=sum(r[7] for r in rows),jams=sum(r[8] for r in rows),
        losses=[sum(r[5][i]==-200 for r in rows) for i in range(3)],wins=[sum(r[5][i]==200 for r in rows) for i in range(3)])
    print('RESULT071'+json.dumps([key,result]))
