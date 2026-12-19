"""Evaluation-only continuation of 017. Never reconstructs or trains weights."""
import ast,csv,hashlib,json,math,pathlib,subprocess,time
import numpy as np
import torch
from poker_lab.game import HoldemState,GameSpec,Action
from open_spiel.python.pytorch import deep_cfr as dc
from dolly2_fullgame_bridge import compact_tensor,menu,action_for_slot
from dolly2_math_core import tensor_features

OUT=pathlib.Path('evidence/evaluation017');OUT.mkdir(parents=True,exist_ok=True)
ROOT=pathlib.Path('frozen-source/research/p02-frozen')
manifest=json.loads((ROOT/'manifest.json').read_text())
for name,expected in manifest['git_blob_sha1'].items():
    b=(ROOT/name).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==expected
tree=ast.parse(pathlib.Path('scripts/dolly2_p02_pilot.py').read_text())
nodes=[n for n in tree.body if (isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('Rival','digest'))
       or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='WORKER' for t in n.targets))]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'verified_adapter','exec'))
tree=ast.parse(pathlib.Path('scripts/dolly2_gameplay_learning.py').read_text())
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('seed','inputs','distribution','ci','metrics','play','write_csv')]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'017_evaluation_functions','exec'))
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
start=time.monotonic();SPEC=GameSpec(stack=400,small_blind=1,big_blind=2)
source=pathlib.Path('research/dolly2-017/evaluation-inputs')
net=dc.MLP(187,[128,128],4,torch.nn.Softmax(dim=-1),923900)
with np.load(source/'actor-8.npz',allow_pickle=False) as z:
    net.load_state_dict({k:torch.from_numpy(z[k].copy()) for k in z.files})
net.eval();expected='f89bb03d525d809b71eedd66807bc210ea51230ae72b00c9cac63fc8cd3b1d39'
assert digest(net)==expected
with (source/'before.csv').open() as f:before=list(csv.DictReader(f))
for r in before:r['net_bb']=float(r['net_bb'])
privacy=0
for i in range(16):
    s=HoldemState.new(seed('privacy',i),SPEC)
    while not s.is_terminal():
        a=s.current_player();d=s.to_dict();deck=d['deck'].copy();j=2*(1-a);k=s._dealt
        deck[j],deck[k]=deck[k],deck[j];d['deck']=deck
        x,m=inputs(s);y,n=inputs(HoldemState.from_dict(d))
        assert np.array_equal(x,y) and np.array_equal(m,n);privacy+=1;s.apply_action(Action('call'))
rival=Rival()
try:after,_,history=play(net,None,rival,'test',1024)
finally:rival.close()
assert digest(net)==expected
write_csv('before.csv',before);write_csv('after.csv',after)
for b,a in zip(before,after):
    assert all(int(b[k])==int(a[k]) for k in ('pair','seat','deck_seed'))
train_decks={seed('train-deck',i) for i in range(2048)}
assert train_decks.isdisjoint(int(r['deck_seed']) for r in after)
b=np.array([r['net_bb'] for r in before]).reshape(-1,2)
a=np.array([r['net_bb'] for r in after]).reshape(-1,2);delta=(a-b).mean(1)*100
report=dict(experiment='017-evaluation-only',before=metrics(before),after=metrics(after),
    paired_improvement_bb100=float(delta.mean()),paired_improvement_ci95=ci(delta),
    restored_actor_identical=True,model_hash=expected,training_updates_this_run=0,
    hidden_information_checks=privacy,train_test_decks_disjoint=True,frozen_test_policy=True,
    max_history=history,seconds=time.monotonic()-start,acceptance=False,
    limitations='Completes evaluation interrupted by 017 timeout. Same predeclared final stage and test deals. One seed, one frozen opponent, heads-up only. Not final acceptance or general multiplayer strength.')
(OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
print('SAVED_POLICY_RESULT '+json.dumps(report),flush=True)
