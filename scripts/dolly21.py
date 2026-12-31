"""One 2–10 seat policy. Paired terminal improvements over the frozen Downside proposal."""
from functools import lru_cache
from pathlib import Path
from statistics import mean, stdev
import json, math
from dolly_ev import Downside, encode, options, predict
from d21_range import Range, commit_memory


@lru_cache(maxsize=3)
def weights(variant=''):
    return json.loads(Path('dolly21'+variant+'.json').read_text())


@lru_cache(maxsize=1)
def inference():
    return Range(json.loads(Path('dolly21-range.json').read_text()))


def scores(heads,x,menu):
    out={x[0]:(0.,0.)}
    for k in menu:
        if k!=x[0]:
            preds=[predict(head,x) for head in heads[str(k)]]
            out[k]=mean(preds),stdev(preds)
    return out


def robust(heads,x,menu):
    # Keep the incumbent at zero and maximize the lower envelope over families.
    q={x[0]:(0.,0.)}
    for m in menu:
        if m!=x[0]:
            estimates=[predict(head,x) for head in heads[str(m)]]
            q[m]=(min(estimates),stdev(estimates))
    return q


def select(q,lam):
    return max(q,key=lambda i:q[i][0]-lam*q[i][1])


class Dolly21(Downside):
    collecting=False
    variant=''
    override=None

    def __init__(self,n,name,snapshot=None):
        super().__init__(n,name,snapshot)
        from copy import deepcopy
        self.frequencies=deepcopy(snapshot.get('frequencies',{})) if snapshot else {}

    def snapshot(self):
        from copy import deepcopy
        return dict(super().snapshot(),frequencies=deepcopy(self.frequencies))

    def start(self,*args):
        super().start(*args)
        self.used21=False
        self.boards={0:()}
        self.records=[]
        self.observed=False

    def observe_board(self,b):
        b=tuple(sorted(b))
        if len(b) in self.boards:
            assert b==self.boards[len(b)]
        self.boards[len(b)]=b

    def observe_public(self,events):
        assert not self.observed
        commit_memory(self,events)
        self.observed=True

    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        self.observe_board(b)
        anchor,target=super().reviewed(h,b,f,c,targets,hist,minimum,public_events)
        if self.used21:return anchor,target
        if self.override is not None:
            idx,choice=self.override
            if idx!=len(self.risk):return anchor,target
            self.used21=True
            return choice,options(self.seat,self.stacks,c,f,targets,minimum)[choice]
        menu=options(self.seat,self.stacks,c,f,targets,minimum)
        if len(menu)<2:return anchor,target
        x=encode(self,h,b,f,c,hist,public_events,anchor)
        post=inference().features(self,h,b,f,public_events,neutral=self.variant=="-blind")
        x.extend(post)
        x.extend([int(self.deviated),self.risk[-1]['base'],
                  sum(m[0]==self.seat and m[2]==1 for m in public_events),
                  sum(m[0]==self.seat and m[2]>=2 for m in public_events),
                  post[0]-x[11],post[0]-x[5]])
        assert len(x)==50 and all(map(math.isfinite,x))
        if self.collecting:
            self.records.append((len(self.risk),x,menu))
            return anchor,target
        if self.variant=="-blind":
            x[34:40]=[0.]*6
            x[48:50]=[0.]*2
        model=weights(self.variant)
        evaluate=robust if model.get('criterion')=='maximin' else scores
        q=evaluate(model['heads'],x,menu)
        chosen=select(q,model['lambda'])
        if chosen!=anchor:
            self.used21=True
            self.risk[-1].update(reason='dolly21',proposal=anchor,slot=chosen,
                                 target=menu[chosen],adv=q[chosen][0],sd=q[chosen][1])
        return chosen,menu[chosen]


class Collector(Dolly21):
    collecting=True


class Robust21(Dolly21):
    """Second research checkpoint. Same inputs and labels, one regressor per domain."""
    variant='-robust'
