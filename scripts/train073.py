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



if __name__=='__main__':
    a=Table073(n,'train')
    alt=Frozen(n,'replay')
    rows=[]
    for h in range(4000):
        i=60000000+shard*4000+h
        stacks,ids,pattern=layout(h,shard+600)
        if h%25==0:g=game(stacks)
        v=run(i,a,stacks,g,ids)
        if not v[-2]:continue
        # Randomize the street to sample independently of future outcomes.
        target=random.Random(i+7300).randrange(4)
        if target>=len(v[-2]):continue
        step,tag,x,opts=v[-2][target]
        vals={}
        for choice in opts:
            w=run(i,alt,stacks,g,ids,(step,choice))
            assert w[2]==1
            vals[choice]=w[0]
        rows.append([i,n,tag,x,v[0],vals])
    Path('train073.json').write_text(json.dumps(rows))
