from train072 import *
from dolly073 import Table073
def run(i,a,stacks,g,ids,override=None):
    hero=ids.index('D')
    a.begin(hero,stacks,2)
    s=g.new_initial_state();rights=Rights();hist=[];samples=[];stages=set();changes=[]
    rng=random.Random(f'073/{n}/{i}')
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
            if override is not None:
                if decisions==override[0]:
                    move=override[1];edit+=1
            elif isinstance(a,Table073) and len(b) not in stages and not edit:
                stages.add(len(b))
                tag,x,opts=a.inputs(h,b,f,c,legal,ids,hist,move)
                if opts:
                    samples.append((decisions,tag,x,opts))
                    proposal=a.choose(tag,x,opts)
                    if proposal is not None:
                        changes.append([tag,proposal,len(b),a.detail['limps'],len(a.detail['pots'])])
                        move=proposal;edit+=1
            jam+=int(move==3)
        elif i%500>=250:
            # Different profile parameters, changing every 125 hands.
            style=(int(ids[p][1:])+i//125)%4
            r=random.Random(f'new073/{n}/{i}/{ids[p]}/{counts[p]}')
            counts[p]+=1
            q=equity_features(h,b,n-1-len(f),48)[0]
            cost=min(stacks[p],max(c))-c[p]
            price=cost/(sum(min(x,stacks[p]) for x in c)+cost)
            strength=q*(n-len(f))
            if style==0 and not b and max(c)==2 and q>.48:move=1
            elif 3 in legal and strength>2.2 and r.random()<.14:move=3
            elif cost and q<price+(.04,.06,.08,.02)[style] and r.random()>(.23,.06,.15,.42)[style]:move=0
            elif 2 in legal and (strength>(1.7,1.45,1.95,2.25)[style] or r.random()<(.09,.21,.05,.04)[style]):move=2
            else:move=1
        else:
            style=int(ids[p][1:])%5
            r=random.Random(f'073/{n}/{i}/{ids[p]}/{counts[p]}')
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
        hist.append((ids[p],len(b),move))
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
    if isinstance(a,Table073):a.observe(ids,hist)
    a.finish(ret[hero])
    return [ret[hero]/2,decisions,edit,side,int(multi),int(any(abs(x-round(x))>1e-6 for x in payouts)),jam,rights.blocks,samples,changes]




from dolly073 import pots,estimate
assert list(pots([40,100,140,200],[40,100,200,200],set(),2))==[(160,0,[0,1,3]),(180,0,[1,3]),(200,60,[3])]
assert list(pots([40,100,140,200],[40,100,200,200],{1},2))==[(160,0,[0,3]),(180,0,[3]),(200,60,[3])]
assert list(pots([40,100,140,200],[40,100,200,200],set(),0))==[(160,0,[1,2,3])]
# A public royal flush ties every possible holding.
heads,shares=estimate((1,2),(32,36,40,44,48),{1:0,2:.8},[(30,1,[1,2]),(40,1,[2])],12)
assert all(q==.5 for q in heads.values()) and abs(shares[0]-1/3)<1e-8 and shares[1]==.5
policy=json.loads(Path('research/dolly2-073/policy073.json').read_text())

from collections import deque
class Short(Table073):
    def observe(self,ids,hist):
        super().observe(ids,hist)
        self.memo={k:deque(v,maxlen=12) for k,v in self.memo.items()}
rows=[]
a=Table073(n,'long',policy)
short=Short(n,'short',policy)
cold=Table073(n,'cold',policy)
ref=Frozen(n,'rc')
for h in range(2000):
    i=64000000+shard*2000+h
    rand=random.Random(f'mix/{shard}/{h//250}')
    ids=['D']+['P'+str(100000+(h//250)*10000+x) for x in rand.sample(range(9999),n-1)]
    random.Random(f'seat/{i}').shuffle(ids)
    if h%10==0:
        stacks=random.Random(f'stacks/{i}').choices([40,100,200,400],k=n)
        g=game(stacks)
    cold.memo.clear()
    vals=[run(i,b,stacks,g,ids) for b in (ref,a,short,cold)]
    for v in vals[1:]:
        if not v[2]:assert v[0]==vals[0][0]
    if h%250==0:assert vals[1]==vals[2]==vals[3]
    assert all(len(q)<=12 for q in short.memo.values())
    rows.append([i,ids.index('D'),[v[0] for v in vals],[v[2] for v in vals],vals[1][3],vals[1][-1]])
Path('mix073.json').write_text(json.dumps(rows))
