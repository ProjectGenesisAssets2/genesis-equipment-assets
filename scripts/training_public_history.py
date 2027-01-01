"""Offline, disclosed practice AI. No connections to players or online tables.
Test earlier public history as a source of information. No policy updates.
"""
import sys, math, csv, hashlib, json
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from ev_host import run, fullgame, n, shard
from dolly_acpc import Academic

SERIES=250
FIT=4
TEST=12
KINDS=('stable','changing')

class Trace(Academic):
    def __init__(self,seed):
        super().__init__(n,'audit')
        self.twin=Academic(n,'audit')
        self.acpc_seed=self.twin.acpc_seed=seed

    def start(self,ids,stacks,bb):
        a=self.twin
        # Hold the entire non-opponent state and random stream fixed.
        a.memo={}
        a.frequencies={}
        a.count=self.count
        a.data=deepcopy(self.data)
        a.pressure=self.pressure
        a.sequence=self.sequence
        self.exposed=any(self.memo.values()) or any(self.frequencies.values())
        self.paired=0
        self.diff=0
        a.start(ids,stacks,bb)
        super().start(ids,stacks,bb)
        assert a.seat==self.seat and a.supervised==self.supervised

    def observe_board(self,board):
        super().observe_board(board)
        if not self.diff:self.twin.observe_board(board)

    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        state=(h,b,f,c,targets,hist,minimum,public_events)
        if not self.diff:
            assert self.mix.getstate()==self.twin.mix.getstate()
            control=self.twin.reviewed(*deepcopy(state))
        chosen=super().reviewed(*state)
        if not self.diff:
            self.paired+=1
            self.diff=int(chosen!=control)
            if not self.exposed:assert not self.diff
        return chosen

    def observe_public(self,events):
        self.completed=tuple(events)
        super().observe_public(events)

    def end(self,net,history):
        # The twin never acts in the game. Stop it at the first different
        # proposal. Do not supply a reward for an alternative it did not play.
        self.twin.seat=None
        super().end(net,history)

def observations(ids,events):
    # Reconstruct from the visible betting stream. No cards, final balances,
    # generator labels, future actions or private simulator state.
    c=[2,1] if n==2 else [1,2]+[0]*(n-2)
    raised=Counter()
    for p,street,slot,added,pot,inc in events:
        assert pot==sum(c)
        high=max(c)
        need=high-c[p]
        if ids[p]!='D':
            context=(street, int(need>0), min(2,raised[street]),int(high==400))
            yield ids[p],context,min(slot,2)
        raised[street]+=int(slot>=2)
        c[p]+=added
        assert c[p]<=400

def newcounts():
    return defaultdict(lambda:[0,0,0])

def simulate(kind,block,training):
    start=(7100000000 if training else 7200000000)+1000000*shard+100000*KINDS.index(kind)+block*1000
    actor=Trace(91000000+start)
    offset=(100000 if training else 200000)+101*block+17*shard
    names=['D']+[f'P{offset+j}' for j in range(n-1)]
    for j in range(SERIES):
        pivot=j%n
        ids=names[pivot:]+names[:pivot]
        res=run(start+j,actor,stacks,game,ids,kind)
        assert res['deck'] not in decks
        decks.add(res['deck'])
        assert actor.observed and actor.seat is None
        assert actor.paired<=res['decisions']
        assert actor.supervised==(n==2)
        yield j,actor,tuple(observations(ids,actor.completed))

stacks=[400]*n
game=fullgame(stacks)
decks=set()
prior=newcounts()
fit_actions=0
for kind in KINDS:
    for block in range(FIT):
        for j,_,samples in simulate(kind,block,True):
            for _,k,action in samples:
                prior[k][action]+=1
                fit_actions+=1
frozen=dict(prior)
rows=[]
for kind in KINDS:
    for block in range(TEST):
        memory=newcounts()
        parts=[Counter(),Counter()]
        for j,actor,samples in simulate(kind,block,False):
            r=parts[int(j>=125)]
            r['hands']+=1
            r['exposed']+=int(actor.exposed and actor.paired>0)
            r['paired']+=actor.paired if actor.exposed else 0
            r['different_hands']+=actor.diff
            for uid,k,action in samples:
                base=frozen.get(k,[0,0,0])
                count=memory[uid,k]
                p=(base[action]+1)/(sum(base)+3)
                q=(12*p+count[action])/(12+sum(count))
                assert 0<p<=1 and 0<q<=1
                r['public_actions']+=1
                r['loss_fixed']-=math.log(p)
                r['loss_history']-=math.log(q)
            # A completed hand alone updates the observer for the next hand.
            for uid,k,action in samples:memory[uid,k][action]+=1
        for phase,r in enumerate(parts):
            assert r['hands']==125 and r['public_actions']>0
            rows.append(dict(seats=n,regime=kind,block=block,half=phase,
                **{k:r[k] for k in ('hands','exposed','paired','different_hands','public_actions','loss_fixed','loss_history')}))
        print(n,kind,block,len(decks),flush=True)
assert prior==frozen and len(decks)==2*(FIT+TEST)*SERIES
with open(f'blocks-{n}.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
Path(f'prior-{n}.json').write_text(json.dumps(dict(seats=n,fit_hands=len(KINDS)*FIT*SERIES,
    fit_actions=fit_actions,rows=[[*k,*v] for k,v in sorted(frozen.items())],
    deck_digest=hashlib.sha256(''.join(sorted(decks)).encode()).hexdigest()),indent=2))
