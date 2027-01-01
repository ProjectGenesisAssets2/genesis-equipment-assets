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

blend=os.getenv("BLEND_DATA")=="1"
total=24 if blend else 16
part=int(os.environ['PART'])
assert 0<=part<16 and n==2
stacks=[400,400]
g=fullgame(stacks)
clock=time.monotonic()
rows=[]
for block in range(total):
    start=(10100000000 if blend else 8100000000)+part*10000+block*250
    rng=random.Random(start)
    family=block%4
    rival=('stable','changing',Opponent(genome(rng),namespace='paired'),Mirror((610000 if blend else 510000)+part*total+block))[family]
    a=Policy(2,'train',mode='collect')
    a.acpc_seed=(3088000000 if blend else 88000000)+part*total+block
    for j in range(250):
        i=start+j
        ids=['D','P'+str(10000+part+block//4)][::1 if j%2 else -1]
        snap=copy.deepcopy(a.snapshot())
        result=run(i,a,stacks,g,ids,rival)
        assert not a.edited
        labels={}
        x=[]
        if a.probe is not None:
            x,menu,paid,pot=a.probe
            if x[40]==0:assert result['bb']==-paid
            for k in menu:
                if k==0:
                    reward=-paid
                else:
                    trial=Policy(2,'train',snapshot=copy.deepcopy(snap),mode='collect')
                    trial.force=k
                    alt=run(i,trial,stacks,g,ids,rival)
                    assert alt['deck']==result['deck'] and trial.probe==a.probe and trial.edited
                    reward=alt['bb']
                labels[k]=[reward,(reward-result['bb'])/pot]
        rows.append([i,result['deck'],family,x,result['bb'],labels])
    print(part,block,len(rows),round(time.monotonic()-clock,3),flush=True)
assert len(rows)==250*total
Path(f'paired-{part}.json').write_text(json.dumps(rows,separators=(',',':'),allow_nan=False))
