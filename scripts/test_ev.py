from ev_host import *
from dolly_ev import Downside as DollyEV, downside_weights as weights, options, choose
from copy import deepcopy
assert choose({1:(0.,0.),3:(1.,1.)},2)==1
assert options(0,[100,100],[2,2],set(),{1:None,2:6,3:100},4)[4]==4
assert 4 not in options(0,[5,20],[2,2],set(),{1:None,3:5},5)
assert 4 not in options(0,[5,20],[2,2],set(),{1:None},None)
rights=Rights()
rights.menu(3,0,[2,2,2],[1,2,3])
rights.note(0,2,12,2)
rights.note(1,12,16,3)
assert rights.menu(3,0,[12,16,2],[0,1,2,3])==[0,1]
assert rights.menu(3,0,[12,16,22],[0,1,2,3])==[0,1,2,3]
for h in range(10):
    stacks,ids,_=layout(25*h,7000+shard)
    g=fullgame(stacks)
    def replay():
        a=DollyEV(n,'test')
        return run(3000000000+shard*100+h,a,stacks,g,ids,'unseen'),a.risk
    assert replay()==replay()
print('EV_REGRESSION_PASS',n,weights()['penalty'])
