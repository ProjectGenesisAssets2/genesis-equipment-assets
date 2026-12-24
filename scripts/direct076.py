"""Independent paired direct-table comparison; no fitting or policy changes."""
from train072 import *
from dolly075 import Dolly075
from dolly076 import Dolly076

group=shard//9
rival='075' if group<2 else '040'
regime=group%2
assert 3<=n<=10 and group<4
def make(version,label):
    if version=='076':return Dolly076(n,label)
    if version=='075':return Dolly075(n,label)
    return Frozen(n,label)
def play(i,agents,versions,stacks,g,ids):
    s=g.new_initial_state()
    rights=Rights()
    rng=random.Random(f'direct076/{n}/{i}')
    f=set();hist=[];counts=[0]*n;edits=0
    mapped={}
    for seat,agent in agents.items():
        if isinstance(agent,Dolly075):
            mapped[seat]=tuple('D' if j==seat else uid for j,uid in enumerate(ids))
            agent.start(mapped[seat],stacks,2)
        else:agent.begin(seat,stacks,2)
    while not s.is_terminal():
        if s.is_chance_node():
            s.apply_action(rng.choice(s.legal_actions()));continue
        p=s.current_player();h,b,c=view(s,p)
        legal=rights.menu(len(b),p,c,s.legal_actions())
        if p in agents:
            a=agents[p]
            if isinstance(a,Dolly075):
                history=[(mapped[p][j],street,m) for j,street,m in hist]
                move=a.action(h,b,f,c,legal,history)
            else:move=a.decide(h,b,f,c,legal)
        else:
            # Existing 076 rival families, isolated new random streams.
            style=(int(ids[p][1:])+i//125)%4 if regime else int(ids[p][1:])%5
            r=random.Random(f'direct076-rival/{n}/{i}/{ids[p]}/{counts[p]}')
            counts[p]+=1
            q=equity_features(h,b,n-1-len(f),48 if regime else 32)[0]
            cost=min(stacks[p],max(c))-c[p]
            price=cost/(sum(min(x,stacks[p]) for x in c)+cost)
            power=q*(n-len(f))
            if regime:
                if style==0 and not b and max(c)==2 and q>.48:move=1
                elif 3 in legal and power>2.2 and r.random()<.14:move=3
                elif cost and q<price+(.04,.06,.08,.02)[style] and r.random()>(.23,.06,.15,.42)[style]:move=0
                elif 2 in legal and (power>(1.7,1.45,1.95,2.25)[style] or r.random()<(.09,.21,.05,.04)[style]):move=2
                else:move=1
            else:
                if style==4 and 3 in legal and (r.random()<.055 or q>.9):move=3
                elif cost and q<price+(.02,.09,.01,.04,.0)[style] and r.random()>(.7,.04,.2,.12,.35)[style]:move=0
                elif 2 in legal and (power>(2.7,1.6,1.35,1.9,1.6)[style] or r.random()<(.01,.03,.28,.1,.15)[style]):move=2
                else:move=1
        assert move in legal
        hist.append((p,len(b),move))
        if move==0:f.add(p)
        s.apply_action(move)
        rights.note(p,max(c),max(view(s,p)[2]),move)
    ret=s.returns()
    assert abs(sum(ret))<1e-5 and all(v>=-z-1e-6 for v,z in zip(ret,stacks))
    _,board,paid=view(s,0)
    assert all(x<=z for x,z in zip(paid,stacks))
    ranks=[eval7.evaluate([CARDS[x] for x in view(s,p)[0]+board]) if len(board)==5 else 0 for p in range(n)]
    payouts=showdown_payouts(paid,[p in f for p in range(n)],ranks)
    assert all(abs(payouts[p]-paid[p]-ret[p])<1e-5 for p in range(n))
    for p,a in agents.items():
        if isinstance(a,Dolly075):
            a.end(ret[p],[(mapped[p][j],street,m) for j,street,m in hist])
        else:a.finish(ret[p])
        if versions[p]=='076':edits=int(a.edit076 is not None)
    p=next(p for p,v in versions.items() if v=='076')
    q=next(p for p,v in versions.items() if v==rival)
    return [ret[p]/2,ret[q]/2,edits]
# Independent tables preserve per-version learning and rotate physical seats.
arms=[(make('076','direct076'),make(rival,'directrival')) for _ in range(2)]
rows=[]
for h in range(500):
    i=94000000+shard*2000+h
    stacks,ids,_=layout(h,shard+9100)
    p=ids.index('D');q=(p+1+(h//n)%(n-1))%n
    ids=list(ids);ids[p]='A';ids[q]='B'
    if h%25==0:g=game(stacks)
    pair=[]
    for k,(a,b) in enumerate(arms):
        x,y=(p,q) if k==0 else (q,p)
        pair.append(play(i,{x:a,y:b},{x:'076',y:rival},stacks,g,ids))
    rows.append([i,p,q,*pair])
    if (h+1)%100==0:print('pairs',h+1,flush=True)
assert len(rows)==500
Path('direct076.json').write_text(json.dumps(dict(shard=shard,n=n,rival=rival,regime=regime,rows=rows)))
