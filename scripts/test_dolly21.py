"""Run by Actions with each table size. No private opponent state supplied."""
from ev_host import fullgame,layout,n,run,shard
from d21_stats import probabilities
from d21_range import decode
from dolly21 import inference,select,Dolly21
from dolly_ev import Downside
from copy import deepcopy
from d21_arms import ARMS,ROBUST
from dolly21 import Robust21,robust
from math import isclose


assert select({1:(0,0),3:(.1,.2)},1)==1
assert select({1:(0,0),3:(.1,.2)},0)==3
events=[(1,0,1,1,3,0),(0,0,2,4,4,4)]
assert list(decode(events,[400,400],2))[-1]==(0,(0,0,0,0),3)
for key in range(21):
    q=probabilities(inference().counts,(0,0,0,0),key)
    assert isclose(sum(q),1.) and min(q)>0
agent=Dolly21(2,'test')
agent.start(('P','D'),[400,400],2)
a=inference().features(agent,(3,37),(),set(),events,256)
b=inference().features(agent,(37,3),(),set(),events,256)
assert a==b and a[4]>0 and a[4]<=1.00000001
assert abs(a[2])>1e-7
agent.observe_public(events)
assert 'P' in agent.frequencies and 'D' not in agent.frequencies
for j in range(8):
    stacks,ids,_=layout(25*j,740000+shard)
    g=fullgame(stacks)
    def replay():
        bot=(Robust21 if ROBUST else Dolly21)(n,'test')
        res=run(4270000000+shard*100+j,bot,stacks,g,ids,'changing')
        assert sum(e['reason']=='dolly21' for e in bot.risk)<=1
        assert bot.observed and bot.seat is None
        return res,bot.risk,bot.snapshot()
    x,log,snap=replay()
    other,rep,_=replay()
    assert x==other and log==rep
    if not any(e['reason']=='dolly21' for e in log):
        assert x==run(4270000000+shard*100+j,Downside(n,'test'),stacks,g,ids,'changing')
    clone=(Robust21 if ROBUST else Dolly21)(n,'test',snapshot=deepcopy(snap))
    assert clone.frequencies==snap['frequencies']
print('DOLLY21_REGRESSION_PASS',n)

if ROBUST:
    heads={'2':[[1,[]],[2,[]],[-.01,[]]]}
    assert select(robust(heads,[1],[1,2]),0)==1
    heads['2'][-1]=[.01,[]]
    assert select(robust(heads,[1],[1,2]),0)==2
