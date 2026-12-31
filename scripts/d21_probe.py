"""Evaluate range forecasts after play in isolated synthetic showdowns."""
import hashlib,json,random,csv
from math import isclose
import eval7
from dolly2_math_core import CARDS
from ev_host import layout,fullgame,n,run,shard,view
from dolly21 import Collector
from d21_arena import Opponent


class Forecast(Collector):
    def start(self,*args):
        super().start(*args)
        self.forecast=None

    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        size=len(self.records)
        move=super().reviewed(h,b,f,c,targets,hist,minimum,public_events)
        if self.forecast is None and len(self.records)>size:
            _,x,_=self.records[-1]
            if x[13]>0 and x[27]>0:
                self.forecast=(h,b,tuple(f),x[34],x[34]-x[36],x[5],x[38])
        return move


def label(deal,g,result,observation):
    # Independent scorer invoked after the hand. No path back into the agent.
    h,b,f,post,prior,long,ess=observation
    deck=list(range(52))
    random.Random(f'ev1/{n}/{deal}').shuffle(deck)
    assert hashlib.sha256(bytes(deck)).hexdigest()==result['deck']
    s=g.new_initial_state()
    for card in deck[:2*n]:
        assert s.is_chance_node()
        s.apply_action(card)
    p=result['seat']
    board=deck[2*n:2*n+5]
    assert set(view(s,p)[0])==set(h) and set(b)==set(board[:len(b)])
    ranks={i:eval7.evaluate([CARDS[c] for c in (*view(s,i)[0],*board)])
           for i in range(n) if i not in f}
    best=max(ranks.values())
    share=int(ranks[p]==best)/list(ranks.values()).count(best)
    return dict(players=n,street=len(b),active=len(ranks),share=share,
                posterior=post,uniform64=prior,uniform384=long,ess64=ess*64)


out=[]
for k,mode in enumerate(('stable','changing','unseen','pressure')):
    for block in range(6):
        a=Forecast(n,'probe')
        opponent=mode
        if mode=='pressure':
            r=random.Random(202100+shard*100+block)
            opponent=Opponent([r.random(),.15 if block%2 else .8,.92,
                               r.random(),.95,.6,r.random(),r.random()],namespace='audit')
        for j in range(200):
            deal=4280000000+20000*shard+2000*k+200*block+j
            stacks,ids,_=layout(j,900000+1000*k+10*shard+block)
            if j%25==0:g=fullgame(stacks)
            result=run(deal,a,stacks,g,ids,opponent)
            assert a.seat is None
            if a.forecast is not None:
                row=label(deal,g,result,a.forecast)
                out.append(dict(deal=deal,regime=mode,block=block,**row))
        print(mode,n,block,len(out),flush=True)
with open(f'forecast-{n}.csv','w',newline='') as fp:
    writer=csv.DictWriter(fp,fieldnames=list(out[0]))
    writer.writeheader()
    writer.writerows(out)
