from train066 import *
base=json.loads(Path('research/dolly2-066/policy066.json').read_text())
class Defense068(RangeBot):
    def __init__(self,name,weights=None):
        super().__init__(name,base)
        self.w068=weights
    def begin(self):
        super().begin()
        self.big=False
        self.last=None
    def act(self,s):
        m=super().act(s)
        d=self.review066
        c=context(s)
        first=not self.big
        if c.cost>=6*c.bb:self.big=True
        if not d:return m
        x=d['x'][:]
        opp=[0]*4
        own=[0]*4
        for street in range(4):
            p=int(street==0)
            for e in s.history:
                if e['street']!=street:continue
                if e['kind']=='raise_to':
                    (own if p==c.hero else opp)[street]+=1
                p=1-p
        x.extend(opp+own+[int(first),c.hero,int(c.cost>=6*c.bb),int(c.cost>=30*c.bb)])
        x.extend([x[1]*min(2,n) for n in opp])
        x.extend([x[6]*int(k==s.street) for k in range(4)])
        d.update(features=x,first=first,street=s.street)
        if self.w068 is not None:
            p=1/(1+math.exp(-sum(a*b for a,b in zip(x,self.w068,strict=True))))
            d['p68']=p
            if s.street==3 and d['proposed']=='call' and c.cost>=6*c.bb:
                old=d['fold']
                d['fold']=p+.025<d['price']
                d['change']=int(d['fold'])-int(old)
                m=Action('fold' if d['fold'] else 'call')
        return m

if __name__=='__main__':
    j=int(os.environ['SHARD'])
    rows=[]
    for z,t in enumerate((0,1,5,10,11,12)):
        a=Defense068(f'train068-{j}-{t}')
        for h in range(z,10000,6):
            i=17000000+j*10000+h
            v,obs=play066(a,HoldemState.new(1702600000+i,spec),i,t,(h//6+j)%2,True)
            if obs:
                _,_,d,r=obs
                rows.append([i,d['features'],r])
    Path('train068.json').write_text(json.dumps(rows))
