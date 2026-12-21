from variable038 import Table,settle,layers,showdown_payouts
import json,os,random,math,pyspiel,eval7
from dolly2_math_core import CARDS,equity_features
from pathlib import Path
from dolly040 import Table as Candidate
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
    rivals=[Table(n,str(p),adaptive=False) for p in range(n)]
    for p,x in enumerate(rivals):x.begin(p,stacks,2)
    s=g.new_initial_state()
    rng=random.Random(f'switch042/{n}/{i}')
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
            r=random.Random(f'switch042/{n}/{i}/{p}/{counts[p]}')
            counts[p]+=1
            if (i//1000)%2==0 or (p+i//50)%2:move=rivals[p].decide(h,b,f,c,legal)
            else:move=1 if r.random()<.82 else r.choice(legal)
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
    s=[(68,158,256,346,658)[(p+i//50)%5] for p in range(n)]
    return s,game(s)


from dolly042 import Table as Switch
a=Candidate(n,'frozen')
b=Table(n,'control',adaptive=False)
c=Switch(n,'dynamic')
rows=[]
for i in range(4000):
    if i%50==0:stacks,g=structure(i)
    active=int(c.remaining>0)
    v=hand(i,a,stacks,g)
    w=hand(i,b,stacks,g)
    u=hand(i,c,stacks,g)
    assert u==(v if active else w)
    if not v[2]:assert w[0]==v[0]
    rows.append([i,u[0],w[0],v[0],active,int(c.signal),u[2]])
    if i%50==49:
        snap=c.checkpoint()
        c=Switch(n,'dynamic',json.loads(json.dumps(snap)))
        assert snap==c.checkpoint()
Path('test.json').write_text(json.dumps(dict(n=n,rows=rows)))
