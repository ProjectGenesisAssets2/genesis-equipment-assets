from train072 import *
from dolly074 import Dolly074, Dolly073
from dolly_final import DollyFinal
from dolly_context import ContextFinal

def fullgame(stacks):
    return pyspiel.load_game('universal_poker',dict(numPlayers=n,betting='nolimit',stack=' '.join(map(str,stacks)),blind='2 1' if n==2 else ' '.join(map(str,[1,2]+[0]*(n-2))),numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',numSuits=4,numRanks=13,numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fullgame'))

def run(i,a,stacks,g,ids,override=None):
    hero=ids.index('D')
    a.start(ids,stacks,2) if isinstance(a,Dolly073) else a.begin(hero,stacks,2)
    s=g.new_initial_state();rights=Rights();hist=[];public_events=[];samples=[];stages=set();changes=[]
    rng=random.Random(f'076/{n}/{i}')
    f=set();counts=[0]*n;log=[];decisions=0;key=None;opts=[];edit=0;jam=0
    while not s.is_terminal():
        if s.is_chance_node():
            s.apply_action(rng.choice(s.legal_actions()))
            continue
        p=s.current_player();raw=s.legal_actions()
        h,b,c=view(s,p)
        if hasattr(a,'observe_board'):a.observe_board(b)
        raises=[k for k in raw if k>=2]
        targets={k:None for k in raw if k<2}
        minimum=min(raises) if raises else None
        if raises:
            top=max(raises);pot=sum(c)+2*max(c)-c[p]
            if minimum<=pot<top:targets[2]=pot
            targets[3]=top
        legal=rights.menu(len(b),p,c,list(targets))
        targets={k:targets[k] for k in legal}
        if not any(k>=2 for k in legal):minimum=None
        target=None
        if p==hero:
            decisions+=1
            if override is None:
                if isinstance(a,DollyFinal):
                    move,target=a.reviewed(h,b,f,c,targets,hist,minimum,public_events=public_events)
                    assert target is None or target in raises
                elif hasattr(a,'reviewed'):
                    move,target=a.reviewed(h,b,f,c,targets,hist,minimum)
                    assert target is None or target in raises
                else:move=a.action(h,b,f,c,legal,hist) if isinstance(a,Dolly073) else a.decide(h,b,f,c,legal)
            else:
                target,prefix,choice=override
                move=a.decide(h,b,f,c,legal)
                if decisions<target:move=prefix[decisions-1]
                elif decisions==target:move=choice;edit+=1
            samples.append(move)
            jam+=int(move==3)
        elif i>=71000000:
            # Different profile parameters, changing every 125 hands.
            style=(int(ids[p][1:])+i//125)%4
            r=random.Random(f'new076/{n}/{i}/{ids[p]}/{counts[p]}')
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
            r=random.Random(f'076/{n}/{i}/{ids[p]}/{counts[p]}')
            counts[p]+=1
            q=equity_features(h,b,n-1-len(f),32)[0]
            cost=min(stacks[p],max(c))-c[p]
            price=cost/(sum(min(x,stacks[p]) for x in c)+cost)
            power=q*(n-len(f))
            if style==4 and 3 in legal and (r.random()<.055 or q>.9):move=3
            elif cost and q<price+(.02,.09,.01,.04,.0)[style] and r.random()>(.7,.04,.2,.12,.35)[style]:move=0
            elif 2 in legal and (power>(2.7,1.6,1.35,1.9,1.6)[style] or r.random()<(.01,.03,.28,.1,.15)[style]):move=2
            else:move=1
        actual=target if target is not None else (targets[move] if move>=2 else move)
        assert actual in raw and (move<2 or actual>=2)
        hist.append((ids[p],len(b),3 if move>=2 and actual==stacks[p] else 2 if move>=2 else move))
        if move==0:f.add(p)
        s.apply_action(actual)
        after=view(s,p)[2]
        public_events.append((p,len(b),move,after[p]-c[p],sum(c),max(0,after[p]-max(c)) if move>=2 else 0))
        rights.note(p,max(c),max(after),move)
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
    if hasattr(a,'observe_public'):a.observe_public(public_events)
    if isinstance(a,Dolly073):a.end(ret[hero],hist)
    else:a.finish(ret[hero])
    return [ret[hero]/2,decisions,edit,side,int(multi),int(any(abs(x-round(x))>1e-6 for x in payouts)),jam,rights.blocks,samples,paid[hero]]






from dolly076 import Dolly076
a=ContextFinal(n,'paired');b=DollyFinal(n,'paired');c=Dolly076(n,'paired')
rows=[]
from collections import Counter
risk=Counter();context=Counter();regime='stable' if shard<9 else 'changing'
for h in range(1000):
    i=(61000000 if shard<9 else 141000000)+shard*2000+h
    stacks,ids,pattern=layout(h,shard+14200)
    if h%25==0:g=fullgame(stacks)
    u=run(i,a,stacks,g,ids);v=run(i,b,stacks,g,ids);w=run(i,c,stacks,g,ids)
    for r in a.risk:
        risk[r['reason']]+=1
        if 'context' in r:context[str(r['street'])+':'+r['reason']]+=1
    rows.append([i,u[0],v[0],w[0],u[6],v[6],w[6]])
def summary(col):
    vals=[r[col] for r in rows]
    return dict(bb100=100*statistics.mean(vals),net=sum(vals),gross_won=sum(max(0,x) for x in vals),gross_lost=sum(min(0,x) for x in vals),large_losses=sum(x<=-30 for x in vals))
out=dict(seats=n,regime=regime,hands=len(rows),contextual=summary(1),previous=summary(2),reference076=summary(3),paired_delta=100*statistics.mean(r[1]-r[2] for r in rows),risk=dict(risk),context=dict(context))
print('CONTEXT_MULTI'+json.dumps(out),flush=True)
Path('context-multi.json').write_text(json.dumps(dict(summary=out,rows=rows)))
