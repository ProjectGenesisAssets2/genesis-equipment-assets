"""Independent matched-deal evaluation of 057 risk envelope, academic virtual chips."""
import json, os, sys, statistics as st, math
from pathlib import Path
from dolly_behavior057 import review, cap, unit
from train_behavior056 import context, convert, agent
import train_behavior056 as old

def run(j):
    old.load()
    Sizing,HoldemState,spec,strength,play,RULES=(old.Sizing,old.HoldemState,old.spec,old.strength,old.play,old.RULES)
    class Risk(Sizing):
        def __init__(self,name,mode):
            super().__init__(name,RULES);self.mode=mode
        def begin(self):
            super().begin()
            self.raises=self.jams=self.extreme=self.vetoes=self.mediumdeep=self.mediumstrong=0
        def act(self,s):
            m=super().act(s)
            if m.kind!='raise_to':return m
            c=context(s);target=m.amount+s._street_start[c.hero]
            q=strength(s,512)
            d=review(c,m.kind,target,q,self.mode)
            if d.kind!=m.kind or d.target!=target:self.vetoes+=1
            m=convert(s,d)
            if m.kind=='raise_to':
                target=m.amount+s._street_start[c.hero]
                self.raises+=1
                self.jams+=int(target==c.high)
                self.extreme+=int(target-c.current>4*c.pot)
                self.mediumdeep+=int(.60<=q<.70 and target==c.high and target-c.current>c.pot)
                self.mediumstrong+=int(.60<=q<.70 and target<c.high and target-c.current>=c.pot)
                assert target<=cap(c,q)
            assert self.mediumdeep==0
            return m
    rows=[]
    for t in (2,3,4,6):
        name=f'holdout057-{j}-{t}'
        bots=[agent(name,enabled=False),agent(name,{'3.0.3':'two_thirds'}),Risk(name,'adaptive'),Risk(name,'strong')]
        for h in range(500):
            i=7300000+j*2000+(2,3,4,6).index(t)*500+h
            initial=HoldemState.new(1702600000+i,spec);seat=h%2;row=[i,t]
            for a in bots:
                a.begin();v=play(initial.clone(),a,i,t,seat)[0];a.finish(v)
                row.append([v,a.raises,a.jams,a.extreme,a.vetoes,getattr(a,'mediumdeep',None),getattr(a,'mediumstrong',None)])
            rows.append(row)
    Path('test057.json').write_text(json.dumps(rows))
    print('holdout',j,len(rows),flush=True)

def report():
    blocks=[json.loads(Path(f'test057-{j}/test057.json').read_text()) for j in range(16)]
    assert all(len(b)==2000 for b in blocks)
    assert len({r[0] for b in blocks for r in b})==32000
    out={}
    for t in (2,3,4,6,'all'):
        subset=[[r for r in b if t=='all' or r[1]==t] for b in blocks]
        result={}
        for ix,label in [(2,'055'),(3,'056_learned'),(4,'057_adaptive'),(5,'057_strong')]:
            rows=[r[ix] for b in subset for r in b]
            d=[100*st.mean(r[ix][0]-r[3][0] for r in b) for b in subset]
            m=st.mean(d);e=2.131*st.stdev(d)/4
            result[label]=dict(hands=len(rows),bb100=100*st.mean(r[0] for r in rows),delta_vs056=m,ci95=[m-e,m+e],raises=sum(r[1] for r in rows),jams=sum(r[2] for r in rows),over4pot=sum(r[3] for r in rows),vetoes=sum(r[4] for r in rows),mediumdeep=sum(r[5] for r in rows) if ix>=4 else None,mediumstrong=sum(r[6] for r in rows) if ix>=4 else None)
        out[str(t)]=result
    Path('report057.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=='__main__':
    if sys.argv[1]=='unit':unit()
    elif sys.argv[1]=='report':report()
    elif sys.argv[1]=='test':run(int(os.environ['SHARD']))
    else:raise ValueError('unknown phase')
