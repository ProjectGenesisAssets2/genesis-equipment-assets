from train072 import *
from dolly_ev import options, encode, Dolly076
import hashlib
from dolly074 import Dolly074, Dolly073
from dolly_final import DollyFinal
from dolly_context import ContextFinal

def fullgame(stacks):
    return pyspiel.load_game('universal_poker',dict(numPlayers=n,betting='nolimit',stack=' '.join(map(str,stacks)),blind='2 1' if n==2 else ' '.join(map(str,[1,2]+[0]*(n-2))),numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',numSuits=4,numRanks=13,numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fullgame'))

def run(i,a,stacks,g,ids,regime, record=None, override=None):
    hero=ids.index('D')
    a.start(ids,stacks,2) if isinstance(a,Dolly073) else a.begin(hero,stacks,2)
    s=g.new_initial_state();rights=Rights();hist=[];public_events=[];samples=[];stages=set();changes=[]
    rng=random.Random(f'ev1/{n}/{i}')
    deck=list(range(52));rng.shuffle(deck)
    signature=hashlib.sha256(bytes(deck)).hexdigest()
    j=0
    f=set();counts=[0]*n;log=[];decisions=0;key=None;opts=[];edit=0;jam=0
    while not s.is_terminal():
        if s.is_chance_node():
            assert deck[j] in s.legal_actions()
            s.apply_action(deck[j]); j+=1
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
            if isinstance(a,DollyFinal) or hasattr(a,'predict_ev'):
                move,target=a.reviewed(h,b,f,c,targets,hist,minimum,public_events=public_events)
            else:
                move=a.action(h,b,f,c,legal,hist)
                if record is not None:
                    menu=options(p,stacks,c,f,targets,minimum)
                    x=encode(a,h,b,f,c,hist,public_events,move)
                    record.append((x,menu,c[p]))
                if override is not None and decisions==override[0]:
                    move,target=override[1:]
                    edit+=1
            samples.append(move)

        elif callable(regime):
            move, target = regime(i, ids[p], counts[p], p, h, b, c, f, stacks,
                                  public_events, targets, minimum)
            counts[p] += 1
        elif regime=='unseen':
            r=random.Random(f'holdout/{n}/{i}/{ids[p]}/{counts[p]}')
            counts[p]+=1
            q=equity_features(h,b,n-1-len(f),128)[0]
            cost=min(stacks[p],max(c))-c[p]
            price=cost/(sum(min(x,stacks[p]) for x in c)+cost)
            # Held-out opponent: noisy logistic continuation, fractional raises.
            prob=1/(1+math.exp(-14*(q-price-.035)))
            if cost and 0 in legal and r.random()>prob:move=0
            elif minimum and r.random()<.035+.58*q**2:
                target=min(max(raises),max(minimum,max(c)+int((sum(c)+cost)*r.choice([.33,.6,1.25]))))
                move=3 if target==stacks[p] else 2
            else:move=1
        elif regime=='changing':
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
        if p == hero:
            jam += int(move >= 2 and actual == stacks[p])
        assert actual in raw and (move<2 or minimum is not None and actual>=minimum)
        assert move>=2 or move in legal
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
    if override: assert edit==1
    return dict(bb=ret[hero]/2,integer_bb=(whole[hero]-paid[hero])/2,
                decisions=decisions,side=side,jam=jam,blocked=rights.blocks,deck=signature,
                loss_stack=int(ret[hero]==-stacks[hero]),seat=hero,depth=stacks[hero]/2)
