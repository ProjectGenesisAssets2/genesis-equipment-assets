"""Fit and evaluate the independent behavior module on virtual-chip games."""
import os,sys,json,copy,bisect,statistics as st,math,collections
from pathlib import Path
from dolly_behavior056 import Context,review,alternatives,ceiling

def unit():
    c=Context(0,0,(100,200),(10000,10000),(),200,400,10000,False,True,True)
    assert review(c,'raise_to',4000).target==500
    c=Context(1,0,(200,200),(10000,10000),(),100,300,10000,False)
    assert review(c,'raise_to',10000).target==400
    assert review(c,'raise_to',10000,'pot').target==600
    assert review(c,'raise_to',300).target==300
    c=Context(3,0,(200,200),(10000,300),(),100,300,10000,False)
    assert review(c,'raise_to',10000).target==300
    c=Context(3,0,(400,400),(500,500),(),100,500,500,False)
    assert review(c,'raise_to',500).target==500
    c=Context(2,0,(500,1000),(10000,10000),(),100,10000,10000,False,True,True)
    assert review(c,'raise_to',10000).kind=='call'
    assert review(c,'fold').kind=='fold'
    c=Context(1,0,(100,100,100),(10000,200,10000),(2,),100,200,10000,False)
    assert review(c,'raise_to',10000).target==200
    try:review(c,'raise_to',10001)
    except ValueError:pass
    else:raise AssertionError('illegal amount accepted')
    print('10 behavior assertions passed')

def load():
    global Sizing,HoldemState,spec,Action,strength,rival,play,RULES
    from learn055_sizing import Sizing,HoldemState,spec,Action,strength,rival,play
    from duel055 import RULES

def context(s):
    f,c,lo,hi=s._legal()
    return Context(s.street,s.current_player(),tuple(map(int,s._contributions)),(s.spec.stack,)*2,(),s.spec.big_blind,lo,hi,any(e['street']==0 and e['kind']=='raise_to' for e in s.history),c,f)

def convert(s,d):
    return Action('raise_to',d.target-s._street_start[s.current_player()]) if d.kind=='raise_to' else Action(d.kind)

def agent(name,rules=None,enabled=True):
    class Guard(Sizing):
        def begin(self):
            super().begin()
            self.vetoes=0
            self.raises=0
            self.jams=0
            self.extreme=0
            self.last=None
        def act(self,s):
            m=super().act(s)
            self.last=None
            if m.kind!='raise_to':return m
            c=context(s);target=m.amount+s._street_start[c.hero]
            if enabled and target>ceiling(c):
                q=strength(s,512)
                key=f'{c.street}.{int(c.cost>0)}.{bisect.bisect_right([.45,.70,.90],q)}'
                opts=alternatives(c)
                d=review(c,m.kind,target,(rules or {}).get(key))
                self.last=(key,opts,d)
                self.vetoes+=1
                m=convert(s,d)
            if m.kind=='raise_to':
                target=m.amount+s._street_start[c.hero]
                self.raises+=1
                self.jams+=int(target==c.high)
                self.extreme+=int(target-c.current>4*c.pot)
                if enabled:assert target<=ceiling(c)
            return m
    return Guard(name,RULES)

def train(j):
    load();rows=[]
    for t in (0,1,5):
        a=agent(f'learn056-{j}-{t}')
        for h in range(600):
            i=7000000+j*1800+(0,1,5).index(t)*600+h
            s=HoldemState.new(1702600000+i,spec);seat=h%2
            a.begin();step=0;row=None
            while not s.is_terminal():
                if s.current_player()!=seat:
                    rival(s,i,step,t);step+=1;continue
                m=a.act(s)
                if row is None and a.last:
                    key,opts,d=a.last
                    vals={}
                    for name,alt in opts.items():
                        if alt.kind==d.kind and alt.target==d.target:continue
                        b=s.clone();b.apply_action(convert(b,alt))
                        vals[name]=play(b,copy.deepcopy(a),i,t,seat,step)[0]
                    row=[i,t,key,vals]
                s.apply_action(m)
            v=s.returns()[seat]/spec.big_blind
            assert sum(s.returns())==0
            a.finish(v)
            if row and row[3]:rows.append(row+[v])
    Path('train056.json').write_text(json.dumps(rows))
    print('training',j,'eligible',len(rows),flush=True)

def fit():
    data=collections.defaultdict(list)
    seen=set()
    for j in range(16):
        for i,t,k,vals,base in json.loads(Path(f'train056-{j}/train056.json').read_text()):
            assert i not in seen;seen.add(i)
            for a,v in vals.items():data[k,a].append((j,v-base))
    rules={};best={};info={}
    for (k,a),rows in sorted(data.items()):
        if len(rows)<100:continue
        n=len(rows);m=st.mean(v for _,v in rows)
        groups=collections.defaultdict(float)
        for j,v in rows:groups[j]+=v-m
        g=len(groups)
        if g<8:continue
        se=math.sqrt(sum(v*v for v in groups.values())*g/(g-1))/n
        score=m-3*se
        info[k+'/'+a]=dict(n=n,mean=m,lower=score)
        if score>max(best.get(k,0),.01):
            rules[k]=a;best[k]=score
    Path('policy056.json').write_text(json.dumps(rules))
    Path('fit056.json').write_text(json.dumps(dict(eligible=len(seen),groups=info,rules=rules)))
    print('learned',rules,'eligible',len(seen),flush=True)

def test(j):
    load();rules=json.loads(Path('policy056.json').read_text());rows=[]
    for t in (2,3,4,6):
        name=f'holdout056-{j}-{t}'
        agents=[agent(name,enabled=False),agent(name),agent(name,rules)]
        for h in range(500):
            i=7100000+j*2000+(2,3,4,6).index(t)*500+h
            initial=HoldemState.new(1702600000+i,spec);seat=h%2;row=[i,t]
            for a in agents:
                a.begin();v=play(initial.clone(),a,i,t,seat)[0];a.finish(v)
                row.append([v,a.raises,a.jams,a.extreme,a.vetoes])
            rows.append(row)
    Path('test056.json').write_text(json.dumps(rows))
    print('holdout',j,len(rows),flush=True)

def report():
    blocks=[json.loads(Path(f'test056-{j}/test056.json').read_text()) for j in range(16)]
    assert all(len(b)==2000 for b in blocks)
    assert len({r[0] for b in blocks for r in b})==32000
    out={}
    for t in (2,3,4,6,'all'):
        subset=[[r for r in b if t=='all' or r[1]==t] for b in blocks]
        result={}
        for ix,label in [(2,'055'),(3,'056_fixed'),(4,'056_learned')]:
            rows=[r[ix] for b in subset for r in b]
            d=[100*st.mean(r[ix][0]-r[2][0] for r in b) for b in subset]
            m=st.mean(d);e=2.131*st.stdev(d)/4
            result[label]=dict(hands=len(rows),bb100=100*st.mean(r[0] for r in rows),delta=m,ci95=[m-e,m+e],raises=sum(r[1] for r in rows),jams=sum(r[2] for r in rows),over4pot=sum(r[3] for r in rows),vetoes=sum(r[4] for r in rows))
        out[str(t)]=result
    Path('report056.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='unit':unit()
    elif stage=='fit':fit()
    elif stage=='report':report()
    else:{'train':train,'test':test}[stage](int(os.environ['SHARD']))
