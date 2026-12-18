"""010: new predeclared training seed, full-game frozen P02 pilot, no export."""
import csv
import hashlib
import json
import math
import pathlib
import random
import subprocess
import time
import numpy as np
import pyspiel
import torch
from poker_lab.game import HoldemState,GameSpec,Action
from dolly2_solver import DollySolver
from dolly2_fullgame_bridge import probabilities,action_for_slot

OUT=pathlib.Path('evidence');OUT.mkdir(exist_ok=True)
ROOT=pathlib.Path('frozen-source/research/p02-frozen')
manifest=json.loads((ROOT/'manifest.json').read_text())
assert manifest['source_commit']=='94920061e669c5e4399e08d69ebc21d87e184a31'
for name,expected in manifest['git_blob_sha1'].items():
    blob=(ROOT/name).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()==expected

WORKER=r'''
const api=require(process.argv[1]);
const rl=require('node:readline').createInterface({input:process.stdin,crlfDelay:Infinity});
function rngFor(seed){let s=seed>>>0;return ()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296}}
let rng;
rl.on('line',line=>{try{const x=JSON.parse(line);if(x.reset!==undefined){rng=rngFor(x.reset);console.log(JSON.stringify({ok:true}));return;}console.log(JSON.stringify(api.decide(x.view,rng)));}catch(e){console.log(JSON.stringify({error:String(e)}));}});
'''


class Rival:
    def __init__(self):
        self.proc=subprocess.Popen(['node','-e',WORKER,str((ROOT/'dolly-v05-practice.cjs').resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    def query(self,x):
        self.proc.stdin.write(json.dumps(x)+'\n');self.proc.stdin.flush()
        line=self.proc.stdout.readline();assert line,'P02 process stopped'
        d=json.loads(line);assert 'error' not in d,d
        return d
    def reset(self,sd):self.query({'reset':sd})
    def act(self,s):
        a=s.current_player();v=s.public_view(a);assert not v['opponent_cards']
        t=v['contributions'];st=v['street_contributions'];stack=v['stacks'][a]
        fold,call,lo,hi=s._legal();owe=max(t)-t[a];pay=min(owe,stack);start=t[a]-st[a]
        view=dict(cards=v['hole_cards'],board=v['board'],stack=stack*50,committed=t[a]*50,
            round=st[a]*50,pot=v['pot']*50,contestablePot=(v['pot']-max(0,t[1-a]-t[a]-pay))*50,
            opponents=1,bb=100,opponentAllIn=v['stacks'][1-a]==0,position=0 if a==1 else 1,
            hand=1,rivalStack=v['stacks'][1-a]*50,rivalRound=st[1-a]*50,scope='offline_fichas_no_canjeables',
            legal=dict(call=pay*50,owe=owe*50,check=pay==0,raise_=lo is not None,
                       min=0 if lo is None else (lo-start)*50,max=(st[a]+stack)*50))
        view['legal']['raise']=view['legal'].pop('raise_')
        d=self.query({'view':view});k=d['action']
        if k=='fold':assert fold and pay>0;return Action('fold')
        if k in ('call','check'):assert call and (k=='check')==(pay==0);return Action('call')
        assert k=='raise' and lo is not None
        # Same frozen comparator adapter as archived E45, only denomination
        # conversion to integer chips. Never project to Dolly's action menu.
        return Action('raise_to',int(max(lo-start,min(hi-start,round(d['to']/50)))))
    def close(self):self.proc.terminate();self.proc.wait(timeout=10)


def seed(domain,i,j=0):
    return int.from_bytes(hashlib.sha256(f'dolly2-010-pilot:{domain}:{i}:{j}'.encode()).digest()[:4],'big')


def digest(net):
    h=hashlib.sha256()
    for k,v in net.state_dict().items():
        assert torch.isfinite(v).all();h.update(k.encode());h.update(v.detach().numpy().tobytes())
    return h.hexdigest()


torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
sd=923900;random.seed(sd);np.random.seed(sd);torch.manual_seed(sd)
game=pyspiel.load_game('universal_poker',dict(numPlayers=2,betting='nolimit',stack='400 400',blind='2 1',
    numRounds=4,firstPlayer='2 1 1 1',numSuits=4,numRanks=13,numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa'))
opts=dict(policy_network_layers=(128,128),advantage_network_layers=(128,128),num_iterations=200,
          num_traversals=64,learning_rate=1e-3,batch_size_advantage=128,batch_size_strategy=128,
          memory_capacity=20000,policy_network_train_steps=1024,advantage_network_train_steps=64,seed=sd,device='cpu')
solver=DollySolver(game,enriched=True,abstract_cards=True,equity_samples=64,**opts)
start=time.monotonic();net,losses,ploss=solver.solve();net.eval();elapsed=time.monotonic()-start;mh=digest(net)
print('P02_TRAINED '+json.dumps(dict(seed=sd,seconds=elapsed,model_hash=mh)),flush=True)
spec=GameSpec(stack=400,small_blind=1,big_blind=2)

# Verify the new inference path is unchanged when only hidden cards change.
privacy=0
for i in range(32):
    s=HoldemState.new(seed('privacy',i),spec)
    while not s.is_terminal():
        a=s.current_player();data=s.to_dict();deck=data['deck'].copy()
        j=2*(1-a);k=s._dealt;deck[j],deck[k]=deck[k],deck[j];data['deck']=deck
        other=HoldemState.from_dict(data)
        assert probabilities(solver,s)==probabilities(solver,other)
        privacy+=1;s.apply_action(Action('call'))

rows=[];decisions=[];max_history=0;rival=Rival();seen=set()
try:
    for pair in range(1024):
        ds=seed('deck',pair);assert ds not in seen;seen.add(ds)
        for seat in (0,1):
            s=HoldemState.new(ds,spec);rng=np.random.default_rng(seed('candidate',pair,seat));rival.reset(seed('p02',pair,1-seat))
            moves=0
            while not s.is_terminal():
                if s.current_player()==seat:
                    p=probabilities(solver,s);slot=int(rng.choice(list(p),p=list(p.values())));act=action_for_slot(s,slot)
                    own=s._contributions[seat];opp=s._contributions[1-seat]
                    decisions.append(dict(pair=pair,seat=seat,street=s.street,own=own,opponent=opp,slot=slot,
                                          fold_probability=p.get(0,0),call_probability=p.get(1,0),allin_facing=opp==400))
                else:act=rival.act(s)
                s.apply_action(act);moves+=1;assert moves<250
                max_history=max(max_history,len(s.raw.history()))
            ret=s.returns();assert sum(ret)==0
            rows.append(dict(pair=pair,seat=seat,deck_seed=ds,net_bb=ret[seat]/2,actions=moves))
        if (pair+1)%128==0:
            print('P02_PROGRESS '+json.dumps(dict(pairs=pair+1,net_bb=sum(r['net_bb'] for r in rows))),flush=True)
finally:
    rival.close()
    for name,data in [('hands.csv',rows),('decisions.csv',decisions)]:
        if data:
            with (OUT/name).open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)

assert digest(net)==mh
v=np.array([r['net_bb'] for r in rows]).reshape(-1,2)
g=float(np.maximum(v,0).sum());l=float(-np.minimum(v,0).sum())
def ci(x):
    x=np.asarray(x,float);mu=float(x.mean());se=float(x.std(ddof=1)/math.sqrt(len(x)));return [mu-1.96*se,mu+1.96*se]
margin=(np.maximum(v,0)-1.3*np.maximum(-v,0)).mean(axis=1)
report=dict(experiment='010',training_seed=sd,options=opts,training_seconds=elapsed,model_hash=mh,
            comparator='Frozen original P02 with original continuous raises',p02_pin=manifest['source_commit'],
            hands=len(rows),independent_pairs=len(v),net_bb=float(v.sum()),gross_gains_bb=g,gross_losses_bb=l,
            ratio=g/l if l else None,bb100=float(v.mean()*100),bb100_ci95=ci(v.mean(axis=1)*100),
            margin_ci95_bb100=ci(margin*100),hidden_information_checks=privacy,max_history=max_history,
            acceptance=False,limitations='One predeclared training seed; 1024 independent pilot deals, below final acceptance 10000. No model export, no multiplayer strength claim.')
(OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
print('P02_PILOT_RESULT '+json.dumps(report),flush=True)
