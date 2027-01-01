"""Matched continuation labels. Simulator outcomes are targets only."""
import os, json, random, copy, time
from pathlib import Path
from ev_host import fullgame,run,n
from dolly_policy import Policy
from dolly_acpc import Academic
from d21_arena import Opponent,genome

class Mirror:
    def __init__(self,seed):
        self.actor=Academic(2,'mirror')
        self.actor.acpc_seed=seed
    def __call__(self,i,uid,count,p,h,b,c,f,stacks,events,menu,minimum):
        # The frozen HU branch is stateless across hands except for RNG indexing.
        if count==0:
            self.actor.seat=None
            self.actor.sequence=i
            self.actor.start(['D','P0'] if p==0 else ['P0','D'],stacks,2)
        assert self.actor.supervised
        return self.actor.reviewed(h,b,f,c,menu,[],minimum,events)

from calibration import posterior
from statistics import mean
import csv

class Record(Academic):
    def observe_public(self,events):
        assert self.seat==0 and events[0][:2]==(1,0)
        self.opened=int(events[0][2]>=2)
        super().observe_public(events)

assert n==2
stacks=[400,400]
g=fullgame(stacks)
decks=set()
counts={'pool':[0,0],'mirror':[0,0]}
rows=[]
for block in range(120):
    start=11100000000+block*1000
    env=block%4
    rival=('stable','changing',Opponent(genome(random.Random(start)),namespace='calibration'),Mirror(4150000+block))[env]
    actor=Record(2,'calibration')
    actor.acpc_seed=4110000000+block
    events=[]
    loss=[]
    for i in range(100):
        if block>=80:
            p=posterior(len(events[-48:]),sum(events[-48:]),counts)
            loss.append((int(env==3)-p)**2)
        r=run(start+i,actor,stacks,g,['D','P'+str(43000+block//4)],rival)
        assert r['deck'] not in decks
        decks.add(r['deck'])
        events.append(actor.opened)
    if block<80:
        pair=counts['mirror' if env==3 else 'pool']
        pair[0]+=sum(events)
        pair[1]+=len(events)
    rows.append(dict(split='fit' if block<80 else 'validation',block=block,environment=env,opened=sum(events),
                 opportunities=len(events),brier=mean(loss) if loss else None))
    if block%10==9:print(block,counts,flush=True)
assert len(decks)==12000 and counts['pool'][1]==6000 and counts['mirror'][1]==2000
by_group=[mean(r['brier'] for r in rows[80:] if (r['environment']==3)==m) for m in [False,True]]
meta=dict(counts=counts,fit_hands=8000,validation_hands=4000,
          balanced_brier=mean(by_group),constant_brier=.25,validation_by_group=by_group)
print(meta)
Path('fit.json').write_text(json.dumps(meta,indent=2))
Path('training-decks.txt').write_text('\n'.join(sorted(decks)))
with open('calibration.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
