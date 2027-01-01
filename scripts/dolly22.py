"""Offline HU experiment. Respond to a public price, never an opponent name."""
import random
from dolly_policy import Policy

def pressure(events, bb):
    return (len(events)>=2 and tuple(events[0][:3])==(1,0,2) and
            tuple(events[1][:3])==(0,0,2) and
            events[0][3]+bb//2==2*bb and events[1][3]+bb==6*bb)

def response(events, bb):
    if (len(events)>=4 and pressure(events,bb) and
        tuple(events[2][:3])==(1,0,2) and events[2][3]==16*bb and
        tuple(events[3][:2])==(0,0)):
        return int(events[3][2]==0)
    return None

def test_bluff(seed,sequence,folds,trials,paid,high,target):
    # Thompson sample of immediate fold equity. The proxy gives up the
    # incremental outlay on resistance. Realized continuation EV is tested separately.
    rng=random.Random(f'pressure/{seed}/{sequence}')
    theta=rng.betavariate(folds+1,trials-folds+1)
    return theta*(paid+high)>(1-theta)*(target-paid)

class Dolly22(Policy):
    def __init__(self,n,name,snapshot=None):
        super().__init__(n,name,snapshot,mode='calibrated')
        self.responses={u:tuple(v) for u,v in (snapshot or {}).get('responses',{}).items()}

    def snapshot(self):
        return dict(super().snapshot(),responses=dict(self.responses))

    def start(self,*args):
        super().start(*args)
        self.attack=self.eligible=False
        self.sample=(0,0)
        if self.supervised:
            uid=self.ids[1-self.seat]
            self.sample=self.responses.get(uid,(0,0))
            self.responses={uid:self.sample}
        else:self.responses={}

    def observe_public(self,events):
        if self.supervised and self.seat==1:
            obs=response(events,self.bb)
            if obs is not None:
                k,n=self.sample
                self.responses[self.ids[0]]=(k+obs,n+1)
        super().observe_public(events)

    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        key=super().reviewed(h,b,f,c,targets,hist,minimum,public_events)
        if not self.supervised or b or self.seat!=1:return key
        if self.attack:
            # The added fourth bet is a pure bluff versus further preflop raises.
            assert 0 in targets and len(public_events)==4
            self.risk[-1].update(reason='end_bluff',proposal=key,slot=0,target=None)
            return 0,None
        target=18*self.bb
        if (key[0]!=0 or len(public_events)!=2 or not pressure(public_events,self.bb)
            or minimum is None or not minimum<=target<targets.get(3,0)):return key
        self.eligible=True
        if not test_bluff(self.acpc_seed,self.sequence,*self.sample,c[1],c[0],target):return key
        self.attack=True
        self.risk[-1].update(reason='pressure',proposal=key,slot=2,target=target)
        return 2,target
