from train072 import *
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

def tests():
    r=Rights()
    assert 2 in r.menu(0,2,[1,2,0],[0,1,2,3])
    r.note(2,2,7,2)
    r.note(0,7,7,1)
    r.note(1,7,9,3)
    assert r.menu(0,2,[7,9,7],[0,1,2,3])==[0,1]
    assert 2 in r.menu(0,2,[7,12,7],[0,1,2,3])
    assert 2 in r.menu(3,2,[7,9,7],[0,1,2,3])
    a=Table072(n,'test')
    for _ in range(48):a.observe([('A',1,True),('B',2,True),('A',1,False)])
    assert a.profile('A')=='limp' and a.profile('B')=='agg' and a.profile('C')=='cold'
    b=Table072(n,'test',snap=json.loads(json.dumps(a.snapshot())))
    assert b.snapshot()==a.snapshot()
    for _ in range(48):b.observe([('A',2,True)])
    assert b.profile('A')=='agg' and a.profile('A')=='limp'
    for bad in (0,-1):
        try:a.begin(0,[bad]+[100]*(n-1),2)
        except ValueError:pass
        else:raise AssertionError('inactive seat accepted')
tests()
def runhand(i,a,stacks,g,ids,override=None):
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
                if key and key.endswith('.free.2.1') and 2 in opts:
                    live=n-len(f)
                    power=live*float(equity_features(tuple(sorted(h)),(),live-1,96)[0])
                    if power<1.4 and (key.startswith('limp.') or a.identity=='pooled'):
                        proposal=2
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
    return [ret[hero]/2,decisions,edit,side,int(multi),int(any(abs(x-round(x))>1e-6 for x in payouts)),jam,key,rights.blocks]


cfg=json.loads(Path('research/dolly2-072/policy072.json').read_text())
pool={kind+'.'+k[4:]:v for k,v in cfg.items() if k.startswith('any.') for kind in ('limp','agg','other')}
active={k:v for k,v in cfg.items() if not k.startswith('any.')}
assert not cfg
rows=[]
for z in range(4):
    players=[Frozen(n,'rc'),Table072(n,'adaptive',active),Table072(n,'pooled',pool)]
    for h in range(500):
        i=53000000+shard*2000+z*500+h
        stacks,ids,pattern=layout(h+500*z,shard+225)
        if h%25==0:g=game(stacks)
        if h%250==0:
            assert all(uid not in players[1].memo and players[1].profile(uid)=='cold' for uid in ids if uid!='D')
        if h%100==0:
            for p in (1,2):
                a=players[p]
                snap=json.loads(json.dumps(a.snapshot()))
                players[p]=Table072(n,a.identity,a.policy,snap)
                assert players[p].snapshot()==snap
        vals=[runhand(i,a,stacks,g,ids) for a in players]
        for v in vals[1:]:
            if not v[2]:assert v[0]==vals[0][0]
        rows.append([i,pattern,ids.index('D'),vals[0][0],vals[2][0],*vals[1]])
Path('valid072.json').write_text(json.dumps(rows))
