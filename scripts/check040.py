import pyspiel,random,json
from pathlib import Path
from dolly040 import Table
from variable038 import settle
from dolly2_math_core import CARDS
import eval7

out={}
for n in range(2,11):
    agents=[Table(n,f'table{n}-{p}') for p in range(n)]
    rng=random.Random(174000+n)
    decisions=layers=0
    for h in range(300):
        if h%30==0:
            stacks=[rng.randint(40,800) for _ in range(n)]
            game=pyspiel.load_game('universal_poker',dict(numPlayers=n,betting='nolimit',
                stack=' '.join(map(str,stacks)),blind='2 1' if n==2 else ' '.join(map(str,[1,2]+[0]*(n-2))),
                numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',numSuits=4,numRanks=13,
                numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa'))
        for p,a in enumerate(agents):a.begin(p,stacks,2)
        s=game.new_initial_state();folded=set()
        def view(p):
            x=s.observation_tensor(p)
            return tuple(i for i,v in enumerate(x[n:n+52]) if v),tuple(i for i,v in enumerate(x[n+52:n+104]) if v),list(map(int,x[n+104:]))
        while not s.is_terminal():
            if s.is_chance_node():s.apply_action(rng.choice(s.legal_actions()));continue
            p=s.current_player();hole,board,paid=view(p)
            a=agents[p].decide(hole,board,folded,paid,s.legal_actions())
            assert a in s.legal_actions()
            if a==0:folded.add(p)
            s.apply_action(a);decisions+=1
        hole,board,paid=view(0)
        ranks=[eval7.evaluate([CARDS[i] for i in view(p)[0]+board]) if len(board)==5 else 0 for p in range(n)]
        order=list(range(n))
        award=settle(paid,folded,ranks,order)
        layers+=sum(sum(x>=c for x in paid)>=2 for c in set(paid) if c)>1
        assert sum(award)==sum(paid)
        for p,a in enumerate(agents):
            a.finish(award[p]-paid[p])
            snap=a.checkpoint()
            agents[p]=Table(n,a.identity,json.loads(json.dumps(snap)))
            assert agents[p].checkpoint()==snap
    out[n]=dict(decisions=decisions,layers=layers)
    print(n,out[n])
Path('check040.json').write_text(json.dumps(out))
