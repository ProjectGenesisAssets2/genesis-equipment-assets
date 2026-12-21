from variable038 import Table,settle,layers,showdown_payouts
import json,os,random,math,pyspiel,eval7
from dolly2_math_core import CARDS,equity_features
from pathlib import Path
from variable040 import Table as Candidate
import collections,statistics
n=int(os.environ['N'])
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
def hand(i,a,stacks,g,override=None):
    hero=i%n;a.begin(hero,stacks,2)
    s=g.new_initial_state()
    rng=random.Random(f'040/{n}/{i}')
    f=set();counts=[0]*n;decisions=0
    while not s.is_terminal():
        if s.is_chance_node():s.apply_action(rng.choice(s.legal_actions()));continue
        p=s.current_player();legal=s.legal_actions()
        h,b,c=view(s,p)
        if p==hero:
            move=a.decide(h,b,f,c,legal);decisions+=1
            if decisions==1:
                a.options=[x for x in legal if x!=move and x!=3]
                if override is not None:move=override
        else:
            r=random.Random(f'040/{n}/{i}/{p}/{counts[p]}')
            counts[p]+=1
            if (i//500)%2==0:
                move=r.choice(legal) if r.random()<.55 else 1
            else:
                q=equity_features(h,b,n-1-len(f),32)[0]
                cost=min(stacks[p],max(c))-c[p]
                price=cost/(sum(min(x,stacks[p]) for x in c)+cost)
                if cost and q<price+.03 and r.random()>.15:move=0
                elif 2 in legal and (q*(n-len(f))>1.5 or r.random()<.12):move=2
                else:move=1
        assert move in legal
        if move==0:f.add(p)
        s.apply_action(move)
    ret=s.returns()
    assert abs(sum(ret))<1e-5 and all(v>=-z-1e-6 for v,z in zip(ret,stacks))
    _,board,paid=view(s,0)
    assert all(x<=z for x,z in zip(paid,stacks))
    ranks=[eval7.evaluate([CARDS[c] for c in view(s,p)[0]+board]) if len(board)==5 else 0 for p in range(n)]
    payouts=showdown_payouts(paid,[p in f for p in range(n)],ranks)
    assert all(abs(payouts[p]-paid[p]-ret[p])<1e-5 for p in range(n)),(i,paid,f,ranks,ret,payouts,str(s))
    whole=settle(paid,f,ranks,list(range(n)))
    assert sum(whole)==sum(paid)
    side=sum(sum(x>=level for x in paid)>=2 for level in set(paid) if level)>1
    a.finish(ret[hero])
    return [ret[hero]/2,decisions,a.edits,int(side),int(sum(v>0 for v in ret)>1)]
def structure(i):
    s=[(40,120,240,400,800)[(p+i//50)%5] for p in range(n)]
    return s,game(s)
a=Candidate(n,'fit',rules={})
samples=collections.defaultdict(list)
for i in range(6000):
    if i%50==0:stacks,g=structure(i)
    v=hand(i,a,stacks,g)
    if v[1]:
        for opt in a.options:
            w=hand(i,Table(n,'alt',adaptive=False),stacks,g,opt)
            samples[a.key,opt].append(w[0]-v[0])
rules={};scores={}
for (key,opt),vals in samples.items():
    if len(vals)<60:continue
    score=statistics.mean(vals)-2*statistics.stdev(vals)/math.sqrt(len(vals))
    if score>scores.get(key,0):scores[key]=score;rules[key]=opt
print(n,rules)
Path('rules.json').write_text(json.dumps(rules))
a=Candidate(n,'candidate',rules=rules)
b=Table(n,'fixed',adaptive=False)
static=Candidate(n,'static',rules=rules)
rows=[]
for i in range(10000,14000):
    if i%50==0:stacks,g=structure(i)
    v=hand(i,a,stacks,g)
    w=hand(i,b,stacks,g)
    static.pressure=.05
    z=hand(i,static,stacks,g)
    if not v[2]:assert w[0]==v[0]
    rows.append([i,*v,w[0],z[0]])
    if i%100==99:
        snap=a.checkpoint();a=Candidate(n,'candidate',json.loads(json.dumps(snap)),rules)
        assert snap==a.checkpoint()
Path('test.json').write_text(json.dumps(dict(n=n,rows=rows,memory=a.checkpoint())))
