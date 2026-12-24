from train076 import *
import train074
rows=[]
class Trace(Dolly076):
    def action(self,h,b,f,c,legal,hist):
        p=self.seat
        a=super().action(h,b,f,c,legal,hist)
        ids=self.ids
        rows.append(dict(s=self.stacks,c=c,f=list(f),h=h,b=b,legal=legal,p=p,bb=self.bb,first=self.turns==1,hist=[[ids.index(u),st,m] for u,st,m in hist],memo=[list(self.memo.get(u,[])) for u in ids],a=int(a)))
        return a
for size in range(2,11):
    import train072,train076
    train072.n=train076.n=size
    a=Trace(size,'trace')
    for j in range(500):
        stacks,ids,pattern=layout(j,9000+size)
        if j%25==0:g=game(stacks)
        run(91000000+size*1000+j,a,stacks,g,ids)
Path('parity076.json').write_text(json.dumps(rows))
