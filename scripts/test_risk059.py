"""Independent matched-deal evaluation of 059 risk envelope, academic virtual chips."""
import json, os, sys, statistics as st, math
from pathlib import Path
from dolly_behavior057 import review, cap
from train_behavior056 import context, convert, agent
import train_behavior056 as old
from dolly_behavior059 import Mixin,unit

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
    class New(Mixin,Sizing):
        def __init__(self,name,mode):
            from learn054 import river
            super().__init__(name,RULES)
            self.size_rules=RULES.copy()
            self.rules=river.copy()
            self.mode=mode
            assert self.rules and not self.size_rules.keys() & self.rules.keys()
    from learn043 import Integrated
    from learn026 import menu, action_for_slot, np
    class RC(Integrated):
        def act(self,s):
            raw=np.asarray(s.raw.information_state_tensor())
            h=list(map(int,np.flatnonzero(raw[2:54])))
            b=list(map(int,np.flatnonzero(raw[54:106])))
            legal=list(menu(s));same=2 in legal and menu(s)[2]==spec.stack
            if same:legal[legal.index(2)]=3
            a=self.table.decide(h,b,set(),list(map(int,s._contributions)),legal)
            return action_for_slot(s,2 if same and a==3 else a)
    rows=[]
    for t in (2,3,4,6,40):
        name=f'paired059-{j}-{t}'
        bots=[agent(name,{'3.0.3':'two_thirds'}),Risk(name,'adaptive'),New(name,'balanced'),New(name,'pressure')]
        controls=[RC() for a in bots] if t==40 else [None]*len(bots)
        for h in range(500):
            i=7900000+j*2500+(2,3,4,6,40).index(t)*500+h
            initial=HoldemState.new(1702600000+i,spec);seat=h%2;row=[i,t]
            for a,b in zip(bots,controls):
                a.begin()
                s=initial.clone()
                if t==40:
                    b.table.begin(1-seat,[spec.stack]*2,spec.big_blind)
                    while not s.is_terminal():
                        s.apply_action((a if s.current_player()==seat else b).act(s))
                    assert sum(s.returns())==0
                    v=s.returns()[seat]/spec.big_blind
                    b.table.finish(-v*spec.big_blind)
                else:v=play(s,a,i,t,seat)[0]
                a.finish(v)
                row.append([v,a.raises,a.jams,a.extreme,a.vetoes,getattr(a,'mediumdeep',None),getattr(a,'mediumstrong',None),int(bool(a.edit)),int(getattr(a,"press059",False))])
            rows.append(row)
    Path('test059.json').write_text(json.dumps(rows))

def report():
    blocks=[json.loads(Path(f'test059-{j}/test059.json').read_text()) for j in range(16)]
    assert all(len(b)==2500 for b in blocks)
    assert len({r[0] for b in blocks for r in b})==40000
    out={}
    for t in (2,3,4,6,40,'all'):
        subset=[[r for r in b if t=='all' or r[1]==t] for b in blocks]
        result={}
        for ix,label in [(2,'056'),(3,'057'),(4,'059_jams'),(5,'059_pressure')]:
            rows=[r[ix] for b in subset for r in b]
            d=[100*st.mean(r[ix][0]-r[3][0] for r in b) for b in subset]
            m=st.mean(d);e=2.131*st.stdev(d)/4
            result[label]=dict(hands=len(rows),bb100=100*st.mean(r[0] for r in rows),delta_vs057=m,ci95=[m-e,m+e],raises=sum(r[1] for r in rows),jams=sum(r[2] for r in rows),adapted=sum(r[8] for r in rows),river=sum(r[7] for r in rows),extreme=sum(r[3] for r in rows),vetoes=sum(r[4] for r in rows),mediumdeep=sum(r[5] for r in rows) if ix>=4 else None,mediumstrong=sum(r[6] for r in rows) if ix>=4 else None)
        out[str(t)]=result
    Path('report059.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=='__main__':
    if sys.argv[1]=='unit':unit()
    elif sys.argv[1]=='report':report()
    elif sys.argv[1]=='test':run(int(os.environ['SHARD']))
    else:raise ValueError('unknown phase')
