import os,csv,random
from mesa import Mesa,STACK
import pyspiel
from ev_host import n,view
def fullgame(stacks):
    return pyspiel.load_game('universal_poker',dict(numPlayers=n,betting='nolimit',stack=' '.join(map(str,stacks)),blind='100 50' if n==2 else ' '.join(map(str,[50,100]+[0]*(n-2))),numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',numSuits=4,numRanks=13,numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fullgame'))


rng=random.Random(7191+n)
sheets=[]
m=Mesa(n,192840+n)
g=fullgame([STACK]*n)
for index in range(80 if n==2 else 24):
    if index:m.deal()
    s=g.new_initial_state()
    cursor=0
    while True:
        while not s.is_terminal() and s.is_chance_node():
            s.apply_action(m.deck[cursor]);cursor+=1
        if m.done:break
        p=m.actor
        assert not s.is_terminal() and s.current_player()==p
        h,b,c=view(s,p)
        assert set(h)==set(m.hole(p)) and set(b)==set(m.board) and list(c)==m.paid,(p,h,m.hole(p),b,m.board,c,m.paid,m.events)
        info=m.view()
        assert all((len(z['cards'])==2)==(z['id']==0) for z in info['players'])
        if m.order[p]!=0:m.ai()
        else:
            a=m.menu()
            options=[('call',None)]*4
            if a['call']:options.append(('fold',None))
            if a['minimum'] is not None:
                lo=a['minimum']
                options+=[('raise',lo),('raise',min(lo+100,STACK)),('raise',STACK),('raise',rng.randint(lo,STACK))]
            m.act(*rng.choice(options))
        _,_,code,*_=m.events[-1]
        move=code if code<2 else m.paid[p]
        assert move in s.legal_actions(),(index,m.events,move)
        s.apply_action(move)
    assert s.is_terminal()
    assert sum(m.net)==0
    for j,res in enumerate(s.returns()):
        assert abs(m.net[m.order[j]]-res)<1.00001
    if not m.reveal:assert all(not z['cards'] for z in m.view()['players'][1:])
    sheets.append([n,index,len(m.events),m.net[0]])
with open(f'table-{n}.csv','w',newline='') as f:
    csv.writer(f).writerows([['players','hand','actions','net_units']]+sheets)
print('OPEN_SPIEL_OK',n,len(sheets),sum(r[2] for r in sheets))
