from dolly075 import Dolly075
import json
from pathlib import Path
class Dolly076(Dolly075):
    def __init__(self,n,name,snapshot=None,rules=None):
        super().__init__(n,name,snapshot)
        self.rules076=json.loads(Path('research/dolly2-076/policy076.json').read_text()) if rules is None else rules
    def start(self,*args):
        super().start(*args)
        self.observations=[]
        self.edit076=None
    def action(self,h,b,f,c,legal,hist):
        m=super().action(h,b,f,c,legal,hist)
        p=self.seat
        if not b or self.edit076 or self.n-len(f)<3 or m not in (0,1) or not {0,1}<=set(legal) or c[p]>=max(c):return m
        if any(x[1]==len(b) for x in self.observations):return m
        _,x,_=self.inputs(h,b,f,c,legal,self.ids,hist,m)
        target=min(self.stacks[p],max(c))
        cost=target-c[p]
        price=cost/(sum(min(v,target) for v in c)+cost)
        q=min(self.detail['equity'])
        behind=int(x[11]>0)
        margin=q-price
        band=sum(margin>=v for v in (-.2,-.1,0,.1,.2))
        key=f'{len(b)}.{m}.{band}.{behind}'
        self.observations.append((self.turns,len(b),key,c[p],cost,price,q,target))
        if self.rules076.get(key)==1-m and (m==1 or target<self.stacks[p]):
            self.edit076=[key,1-m,self.turns]
            return 1-m
        return m
