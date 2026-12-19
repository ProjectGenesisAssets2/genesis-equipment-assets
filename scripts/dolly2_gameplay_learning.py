"""017: continue the existing Dolly policy using on-policy played experiences.

Frozen P02 is the training opponent. Terminal chip returns, not win labels,
train a public-information value baseline and a clipped policy update. All
checkpoints are evaluated on the same disjoint paired deals, without updates.
This pilot tests adaptation to P02; it does not establish general poker skill.
"""
import ast
import copy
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
from poker_lab.game import HoldemState, GameSpec
from dolly2_solver import DollySolver
from dolly2_fullgame_bridge import compact_tensor, menu, action_for_slot
from dolly2_math_core import tensor_features

OUT=pathlib.Path('evidence/gameplay017'); OUT.mkdir(parents=True,exist_ok=True)
PRIVATE=pathlib.Path('private-checkpoints'); PRIVATE.mkdir(exist_ok=True)
ROOT=pathlib.Path('frozen-source/research/p02-frozen')
manifest=json.loads((ROOT/'manifest.json').read_text())
assert manifest['source_commit']=='94920061e669c5e4399e08d69ebc21d87e184a31'
for name,expected in manifest['git_blob_sha1'].items():
    blob=(ROOT/name).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()==expected
# Reuse the verified comparator adapter without importing 010's experiment.
source=ast.parse(pathlib.Path('scripts/dolly2_p02_pilot.py').read_text())
nodes=[n for n in source.body if (isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('Rival','digest'))
       or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='WORKER' for t in n.targets))]
from poker_lab.game import Action
exec(compile(ast.Module(body=nodes,type_ignores=[]),'verified_010_adapter','exec'))

def seed(domain,i,j=0):
    return int.from_bytes(hashlib.sha256(f'dolly2-017:{domain}:{i}:{j}'.encode()).digest()[:4],'big')

def inputs(state):
    x=tensor_features(compact_tensor(state),2,64)
    x[2:106]=0
    mask=np.zeros(4,np.float32)
    mask[list(menu(state))]=1
    return x,mask

def distribution(net,x,mask):
    p=net(x)*mask
    z=p.sum(-1,keepdim=True)
    if not torch.isfinite(z).all() or not (z>0).all():raise ValueError('Invalid legal policy')
    return p/z

def ci(x):
    a=np.asarray(x,float);mu=float(a.mean());se=float(a.std(ddof=1)/math.sqrt(len(a)))
    return [mu-1.96*se,mu+1.96*se]

def metrics(rows):
    a=np.array([r['net_bb'] for r in rows]).reshape(-1,2)
    gains=float(np.maximum(a,0).sum());losses=float(-np.minimum(a,0).sum())
    return dict(hands=len(rows),pairs=len(a),net_bb=float(a.sum()),bb100=float(a.mean()*100),
                ci95_bb100=ci(a.mean(1)*100),gains_bb=gains,losses_bb=losses,
                gain_loss_ratio=gains/losses if losses else None)

def play(net,critic,rival,domain,pairs,start=0,collect=False):
    rows=[];experience=[];max_history=0
    for pair in range(start,start+pairs):
        ds=seed(domain+'-deck',pair)
        for seat in (0,1):
            s=HoldemState.new(ds,SPEC)
            rng=np.random.default_rng(seed(domain+'-actor',pair,seat))
            rival.reset(seed(domain+'-p02',pair,1-seat))
            trace=[];moves=0
            while not s.is_terminal():
                if s.current_player()==seat:
                    x,mask=inputs(s)
                    with torch.no_grad():
                        xt=torch.from_numpy(x)[None];mt=torch.from_numpy(mask)[None]
                        p=distribution(net,xt,mt)[0].numpy().astype(float);p/=p.sum()
                        value=float(critic(xt)[0,0]) if collect else 0.
                    a=int(rng.choice(4,p=p));assert mask[a]==1
                    if collect:trace.append((x,mask,a,math.log(p[a]),value,pair,seat))
                    act=action_for_slot(s,a)
                else:act=rival.act(s)
                s.apply_action(act);moves+=1;assert moves<250
                max_history=max(max_history,len(s.raw.history()))
            ret=s.returns();assert sum(ret)==0
            # One unit = the starting 400-chip stack. All decisions receive
            # return-to-go; sunk contribution is an action-independent baseline.
            target=ret[seat]/400.
            for t in trace:experience.append((*t,target))
            rows.append(dict(pair=pair,seat=seat,deck_seed=ds,net_bb=ret[seat]/2,actions=moves))
    return rows,experience,max_history

def update(net,critic,actor_opt,value_opt,exp):
    x=torch.tensor(np.stack([e[0] for e in exp]));m=torch.tensor(np.stack([e[1] for e in exp]))
    a=torch.tensor([e[2] for e in exp]);old=torch.tensor([e[3] for e in exp])
    val=torch.tensor([e[4] for e in exp]);target=torch.tensor([e[7] for e in exp])
    advantage=target-val
    advantage=(advantage-advantage.mean())/advantage.std().clamp_min(1e-6)
    before=digest(net);stats=[]
    # PPO keeps the collected behavior policy fixed for this update only.
    # Old samples are archived, never reused as if they were on-policy.
    for epoch in range(4):
        for ids in torch.randperm(len(exp)).split(256):
            p=distribution(net,x[ids],m[ids]);logp=p.gather(1,a[ids,None]).squeeze(1).clamp_min(1e-12).log()
            ratio=(logp-old[ids]).exp()
            surrogate=torch.minimum(ratio*advantage[ids],ratio.clamp(.8,1.2)*advantage[ids])
            entropy=-(p*p.clamp_min(1e-12).log()).sum(1).mean()
            actor_loss=-surrogate.mean()-.005*entropy
            actor_opt.zero_grad();actor_loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),.5);actor_opt.step()
            predicted=critic(x[ids]).squeeze(1)
            value_loss=(predicted-target[ids]).square().mean()
            value_opt.zero_grad();value_loss.backward()
            torch.nn.utils.clip_grad_norm_(critic.parameters(),1.);value_opt.step()
            assert torch.isfinite(actor_loss) and torch.isfinite(value_loss)
            stats.append((float(actor_loss.detach()),float(value_loss.detach())))
        with torch.no_grad():
            p=distribution(net,x,m);new=p.gather(1,a[:,None]).squeeze(1).clamp_min(1e-12).log()
            logratio=new-old;kl=float(((logratio.exp()-1)-logratio).mean())
        if kl>.025:break
    assert digest(net)!=before,'No policy update occurred'
    return dict(decisions=len(exp),mean_return=float(target.mean()),advantage_std=float((target-val).std()),
                actor_loss=stats[-1][0],value_loss=stats[-1][1],approx_kl=kl,epochs=epoch+1)

def save_checkpoint(stage,net,critic,actor_opt,value_opt,exp):
    path=PRIVATE/f'checkpoint-{stage}.pt'
    # Optimizer and random states make the learning state resumable. Replay
    # remains diagnostic: resumption must collect new on-policy experiences.
    torch.save(dict(format='dolly-gameplay-017-v1',stage=stage,actor=net.state_dict(),
                    critic=critic.state_dict(),actor_optimizer=actor_opt.state_dict(),
                    value_optimizer=value_opt.state_dict(),torch_rng=torch.get_rng_state(),
                    numpy_rng=np.random.get_state(),python_rng=random.getstate(),
                    input_size=187,completed_training_pairs=stage*256,training_seed=923900,
                    experiences=exp,model_hash=digest(net)),path)
    subprocess.run(['openssl','cms','-encrypt','-binary','-aes256','-in',str(path),'-outform','DER',
                    '-out',str(OUT/f'checkpoint-{stage}.pt.cms'),'research/dolly2-017/model-recipient.pem'],check=True)
    return dict(stage=stage,model_hash=digest(net),plaintext_sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def write_csv(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def learning_contract():
    # Independent one-step reference: action 0 always pays +1, action 1 -1.
    # Identical observations prevent memorizing labels by row identity.
    actor=torch.nn.Sequential(torch.nn.Linear(2,4),torch.nn.Softmax(dim=-1))
    torch.nn.init.zeros_(actor[0].weight);torch.nn.init.zeros_(actor[0].bias)
    value=torch.nn.Linear(2,1);torch.nn.init.zeros_(value.weight);torch.nn.init.zeros_(value.bias)
    x=np.zeros(2,np.float32);m=np.array([1,1,0,0],np.float32)
    exp=[(x,m,i%2,math.log(.5),0.,i,0,1. if i%2==0 else -1.) for i in range(512)]
    update(actor,value,torch.optim.Adam(actor.parameters(),lr=.01),torch.optim.Adam(value.parameters(),lr=.01),exp)
    with torch.no_grad():p=distribution(actor,torch.tensor(x)[None],torch.tensor(m)[None])[0]
    assert p[0]>.5 and p[1]<.5 and p[2]==p[3]==0
    return dict(positive_action_probability=float(p[0]),negative_action_probability=float(p[1]),illegal_mass=0.)

torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
contract=learning_contract();(OUT/'learning-contract.json').write_text(json.dumps(contract)+'\n')
print('LEARNING_CONTRACT '+json.dumps(contract),flush=True)
random.seed(923900);np.random.seed(923900);torch.manual_seed(923900)
SPEC=GameSpec(stack=400,small_blind=1,big_blind=2)
game=pyspiel.load_game('universal_poker',dict(numPlayers=2,betting='nolimit',stack='400 400',blind='2 1',
    numRounds=4,firstPlayer='2 1 1 1',numSuits=4,numRanks=13,numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa'))
opts=dict(policy_network_layers=(128,128),advantage_network_layers=(128,128),num_iterations=200,
          num_traversals=64,learning_rate=1e-3,batch_size_advantage=128,batch_size_strategy=128,
          memory_capacity=20000,policy_network_train_steps=1024,advantage_network_train_steps=64,seed=923900,device='cpu')
solver=DollySolver(game,enriched=True,abstract_cards=True,equity_samples=64,**opts)
t0=time.monotonic();net,_,_=solver.solve();net.eval()
initial_hash=digest(net);print('WARMSTART '+json.dumps(dict(hash=initial_hash,seconds=time.monotonic()-t0)),flush=True)
assert solver._embedding_size==187
critic=torch.nn.Sequential(torch.nn.Linear(187,128),torch.nn.Tanh(),torch.nn.Linear(128,64),torch.nn.Tanh(),torch.nn.Linear(64,1))
torch.nn.init.zeros_(critic[-1].weight);torch.nn.init.zeros_(critic[-1].bias)
actor_opt=torch.optim.Adam(net.parameters(),lr=1e-4)
value_opt=torch.optim.Adam(critic.parameters(),lr=1e-3)
baseline=copy.deepcopy(net);baseline_hash=digest(baseline)
train_decks={seed('train-deck',i) for i in range(2048)}
test_decks={seed('test-deck',i) for i in range(1024)}
assert len(train_decks)==2048 and len(test_decks)==1024 and not train_decks&test_decks
# Counterfactual privacy: change opponent cards, keep own/public information.
privacy=0
for i in range(16):
    s=HoldemState.new(seed('privacy',i),SPEC)
    while not s.is_terminal():
        a=s.current_player();d=s.to_dict();deck=d['deck'].copy();j=2*(1-a);k=s._dealt
        deck[j],deck[k]=deck[k],deck[j];d['deck']=deck
        x,m=inputs(s);y,n=inputs(HoldemState.from_dict(d))
        assert np.array_equal(x,y) and np.array_equal(m,n);privacy+=1
        s.apply_action(Action('call'))
rival=Rival();checkpoints=[];progress=[];all_experiences=[];train_rows=[]
try:
    checkpoints.append(save_checkpoint(0,net,critic,actor_opt,value_opt,[]))
    before,_,h0=play(baseline,critic,rival,'test',1024)
    write_csv('before.csv',before);print('BEFORE '+json.dumps(metrics(before)),flush=True)
    for stage in range(1,9):
        rows,exp,h=play(net,critic,rival,'train',256,start=(stage-1)*256,collect=True)
        train_rows.extend(rows);all_experiences.extend(exp)
        stats=update(net,critic,actor_opt,value_opt,exp)
        checkpoints.append(save_checkpoint(stage,net,critic,actor_opt,value_opt,all_experiences))
        stats.update(stage=stage,training=metrics(rows),max_history=h,seconds=time.monotonic()-t0)
        progress.append(stats);(OUT/'progress.json').write_text(json.dumps(progress,indent=2)+'\n')
        print('LEARNING '+json.dumps(stats),flush=True)
    frozen=digest(net);after,_,h1=play(net,critic,rival,'test',1024)
    assert digest(net)==frozen and digest(baseline)==baseline_hash
    saved=torch.load(PRIVATE/'checkpoint-8.pt',weights_only=False)
    restored=copy.deepcopy(net);restored.load_state_dict(saved['actor'])
    assert digest(restored)==frozen and saved['completed_training_pairs']==2048
    assert len(saved['experiences'])==len(all_experiences)
    write_csv('after.csv',after);write_csv('training-hands.csv',train_rows)
    b=np.array([r['net_bb'] for r in before]).reshape(-1,2)
    a=np.array([r['net_bb'] for r in after]).reshape(-1,2)
    difference=(a-b).mean(1)*100
    report=dict(experiment='017',training_hands=len(train_rows),training_decisions=len(all_experiences),
                updates=progress,checkpoints=checkpoints,before=metrics(before),after=metrics(after),
                paired_improvement_bb100=float(difference.mean()),paired_improvement_ci95=ci(difference),
                hidden_information_checks=privacy,train_test_decks_disjoint=True,
                frozen_test_policy=True,initial_hash=initial_hash,final_hash=frozen,
                restored_actor_identical=True,learning_contract=contract,
                max_eval_history=max(h0,h1),seconds=time.monotonic()-t0,acceptance=False,
                limitations='One training seed, P02-specific opponent, 1024 independent evaluation deals; no multiplayer or final 30-percent acceptance. Test results never enter gradients or checkpoint selection; final stage is predeclared. Monte Carlo return is noisy; a lost hand is not automatically an error.')
    (OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print('GAMEPLAY_RESULT '+json.dumps(report),flush=True)
finally:rival.close()
