from variable038 import Table,settle,layers,showdown_payouts
import json,os,random,math,pyspiel,eval7
from dolly2_math_core import CARDS,equity_features
from pathlib import Path
from dolly040 import Table as Frozen
import collections,statistics
shard=int(os.environ['SHARD'])
n=2+shard%9
assert settle([120,240,400,400],{2},[4,3,10,2],[1,2,3,0])==[480,360,0,320]
assert settle([51,51,51],{1},[5,10,5],[2,0,1])==[76,0,77]
assert settle([300,100,50],set(),[1,2,3],[0,1,2])==[200,100,150]
assert list(layers([0,100,400,400],set(),0,80))==[(320,3)]
assert list(layers([0,100,400,400],{3},0,250))==[(400,2),(450,1)]
def game(stacks):
    return pyspiel.load_game('universal_poker',dict(numPlayers=n,betting='nolimit',
        stack=' '.join(map(str,stacks)),blind='2 1' if n==2 else ' '.join(map(str,[1,2]+[0]*(n-2))),
        numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',numSuits=4,numRanks=13,
        numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa'))
def view(s,p):
    x=s.observation_tensor(p)
    return tuple(i for i,v in enumerate(x[n:n+52]) if v),tuple(i for i,v in enumerate(x[n+52:n+104]) if v),tuple(map(int,x[n+104:]))

from collections import deque
window,minimum,threshold,cap,_=json.loads(Path('research/dolly2-071/policy071.json').read_text())['params']

class Table072(Frozen):
    def __init__(self,n,name,policy=None,snap=None):
        super().__init__(n,name,snap['core'] if snap else None)
        self.policy=policy or {}
        self.memo={k:deque(v,maxlen=window) for k,v in (snap['public'] if snap else {}).items()}
    def snapshot(self):
        return dict(core=self.checkpoint(),public={k:list(v) for k,v in self.memo.items()})
    def observe(self,log):
        first={}
        for uid,a,unraised in log:
            if uid=='D':continue
            if uid not in first:first[uid]=[a,unraised,None]
            elif first[uid][0]==1 and first[uid][1] and first[uid][2] is None:first[uid][2]=a
        for uid,row in first.items():
            self.memo.setdefault(uid,deque(maxlen=window)).append(row)
    def profile(self,uid):
        hist=self.memo.get(uid,())
        faced=[a for a in hist if a[1]]
        replies=[x[2] for x in faced if x[2]!=None]
        if len(hist)<minimum:return 'cold'
        if len(faced)>=minimum and sum(x[0]==1 for x in faced)>=threshold*len(faced) and (1+sum(a>=2 for a in replies))/(6+len(replies))<=cap:return 'limp'
        if sum(x[0]>=2 for x in hist)>=.25*len(hist):return 'agg'
        return 'other'
    def first072(self,h,b,f,c,legal,ids,log,base):
        if not log or b:return None,[]
        hero=self.seat
        cost=min(max(c),self.stacks[hero])-c[hero]
        raisers=[uid for uid,a,_ in log if a>=2]
        seen=[uid for uid,a,_ in log if a==1]
        labels=[self.profile(uid) for uid in (raisers[-1:] or seen)]
        if not labels or 'cold' in labels:return None,[]
        live=self.n-len(f)
        q=float(equity_features(tuple(sorted(h)),(),live-1,96)[0])
        force=any(i not in f and c[i]==max(c)==self.stacks[i] for i in range(self.n))
        price='jam' if force or c[hero]+cost==self.stacks[hero] else 'raise' if raisers else 'blind' if cost else 'free'
        kind='agg' if 'agg' in labels else 'limp' if all(x=='limp' for x in labels) else 'other'
        power=sum(q*live>=v for v in (.85,1.25,1.75))
        key=f'{kind}.{price}.{power}.{base}'
        opts=[a for a in (0,1,2) if a in legal and a!=base]
        target=sum(c)+2*max(c)-c[hero]
        if 2 in opts and (target>=self.stacks[hero] or target>max(self.stacks[i] for i in range(self.n) if i not in f and i!=hero) or price=='jam' or q*live<1.25):opts.remove(2)
        return key,opts

class Rights:
    def __init__(self):
        self.street=None
        self.blocks=0
    def menu(self,street,p,c,legal):
        if street!=self.street:
            self.street=street
            self.inc=2
            self.last={}
        if p in self.last and max(c)-self.last[p]<self.inc:
            self.blocks+=int(any(x>=2 for x in legal))
            return [x for x in legal if x<2]
        return legal
    def note(self,p,before,after,move):
        if move>=2:self.inc=max(self.inc,after-before)
        self.last[p]=after

def hand(i,a,stacks,g,ids,override=None):
    hero=ids.index('D')
    a.begin(hero,stacks,2)
    s=g.new_initial_state();rights=Rights()
    rng=random.Random(f'072/{n}/{i}')
    f=set();counts=[0]*n;log=[];decisions=0;key=None;opts=[];edit=0;jam=0
    while not s.is_terminal():
        if s.is_chance_node():
            s.apply_action(rng.choice(s.legal_actions()))
            continue
        p=s.current_player();legal=s.legal_actions()
        h,b,c=view(s,p)
        legal=rights.menu(len(b),p,c,legal)
        if p==hero:
            move=a.decide(h,b,f,c,legal);decisions+=1
            if decisions==1 and isinstance(a,Table072):
                key,opts=a.first072(h,b,f,c,legal,ids,log,move)
                proposal=a.policy.get(key) if override is None else override
                if override is not None:assert proposal in opts
                if proposal in opts:move=proposal;edit=1
            jam+=int(move==3)
        else:
            style=int(ids[p][1:])%5
            r=random.Random(f'072/{n}/{i}/{ids[p]}/{counts[p]}')
            counts[p]+=1
            q=equity_features(h,b,n-1-len(f),32)[0]
            cost=min(stacks[p],max(c))-c[p]
            price=cost/(sum(min(x,stacks[p]) for x in c)+cost)
            power=q*(n-len(f))
            if style==4 and 3 in legal and (r.random()<.055 or q>.9):move=3
            elif cost and q<price+(.02,.09,.01,.04,.0)[style] and r.random()>(.7,.04,.2,.12,.35)[style]:move=0
            elif 2 in legal and (power>(2.7,1.6,1.35,1.9,1.6)[style] or r.random()<(.01,.03,.28,.1,.15)[style]):move=2
            else:move=1
        assert move in legal
        if not b:log.append((ids[p],move,max(c)==2 and c[p]<2))
        if move==0:f.add(p)
        s.apply_action(move)
        rights.note(p,max(c),max(view(s,p)[2]),move)
    ret=s.returns()
    assert abs(sum(ret))<1e-5 and all(v>=-z-1e-6 for v,z in zip(ret,stacks))
    _,board,paid=view(s,0)
    assert all(x<=z for x,z in zip(paid,stacks))
    ranks=[eval7.evaluate([CARDS[x] for x in view(s,p)[0]+board]) if len(board)==5 else 0 for p in range(n)]
    payouts=showdown_payouts(paid,[p in f for p in range(n)],ranks)
    assert all(abs(payouts[p]-paid[p]-ret[p])<1e-5 for p in range(n)),(i,paid,f,ranks,ret,payouts)
    whole=settle(paid,f,ranks,list(range(n)))
    assert sum(whole)==sum(paid)
    side=int(any(0<paid[p]==stacks[p] and sum(x>paid[p] for x in paid)>=2 for p in range(n)))
    multi=sum(x==z for x,z in zip(paid,stacks))>=2
    if isinstance(a,Table072):a.observe(log)
    a.finish(ret[hero])
    return [ret[hero]/2,decisions,edit,side,int(multi),int(any(abs(x-round(x))>1e-6 for x in payouts)),jam,key,opts]


def layout(i,shard):
    depth=(40,100,200,400)
    pattern=(i//25+shard)%5
    stacks=[depth[pattern] if pattern<4 else depth[(p+i//25)%4] for p in range(n)]
    ids=['D']+['P'+str((shard+i//250)*20+p+(shard+i//250)%5) for p in range(n-1)]
    offset=i%n
    assert len(set(ids))==n
    return stacks,ids[-offset:]+ids[:-offset],pattern

if __name__=='__main__':
    a=Table072(n,'train')
    rows=[]
    for h in range(2000):
        i=50000000+shard*2000+h
        stacks,ids,pattern=layout(h,shard)
        if h%25==0:g=game(stacks)
        snap=a.snapshot()
        v=hand(i,a,stacks,g,ids)
        if v[-1]:
            alt={}
            for choice in v[-1]:
                b=Table072(n,'train',snap=snap)
                alt[choice]=hand(i,b,stacks,g,ids,choice)[0]
            rows.append([i,n,v[-2],v[0],alt])
    Path('train072.json').write_text(json.dumps(rows))
