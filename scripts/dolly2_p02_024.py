import csv,hashlib,json,os,pathlib
import torch,numpy as np
from open_spiel.python.pytorch import deep_cfr as dc
import ast,subprocess
from poker_lab.game import Action
from poker_lab.game import HoldemState,GameSpec
from dolly2_math_core import tensor_features
from dolly2_fullgame_bridge import compact_tensor,menu,action_for_slot
from dolly2_risk019 import choose
from dolly2_risk023 import decide

torch.set_num_threads(1)
spec=GameSpec(stack=400,small_blind=1,big_blind=2)
ROOT=pathlib.Path('frozen-source/research/p02-frozen')
manifest=json.loads((ROOT/'manifest.json').read_text())
assert manifest['source_commit']=='94920061e669c5e4399e08d69ebc21d87e184a31'
for name,expected in manifest['git_blob_sha1'].items():
    b=(ROOT/name).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==expected
tree=ast.parse(pathlib.Path('scripts/dolly2_p02_pilot.py').read_text())
nodes=[n for n in tree.body if (isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('Rival','digest')) or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='WORKER' for t in n.targets))]
assert len(nodes)==3
exec(compile(ast.Module(body=nodes,type_ignores=[]),'verified_adapter','exec'))
bot=Rival()
actor=dc.MLP(187,[128,128],4,torch.nn.Softmax(dim=-1),923900)
with np.load('research/dolly2-017/evaluation-inputs/actor-8.npz',allow_pickle=False) as z:
    actor.load_state_dict({k:torch.from_numpy(z[k].copy()) for k in z.files})
actor.eval()
def digest(net):
    h=hashlib.sha256()
    for k,v in net.state_dict().items():h.update(k.encode());h.update(v.detach().numpy().tobytes())
    return h.hexdigest()
frozen=digest(actor),manifest['source_commit']
assert frozen[0]=='f89bb03d525d809b71eedd66807bc210ea51230ae72b00c9cac63fc8cd3b1d39'
def seed(*x):return int.from_bytes(hashlib.sha256(repr(('Dolly024',*x)).encode()).digest()[:8],'big')%2**32
def proposal(s,u):
    x=tensor_features(compact_tensor(s),2,64)
    x[2:106]=0
    with torch.no_grad():p=actor(torch.from_numpy(x)[None])[0].numpy().astype(float)
    p[[i for i in range(4) if i not in menu(s)]]=0
    return int(np.random.default_rng(u).choice(4,p=p/p.sum()))
def move(s,u,version):
    a=proposal(s,u)
    if version==19:return action_for_slot(s,choose(s,a,menu(s)))
    return action_for_slot(s,decide(s,a))
shard=int(os.environ['SHARD'])
decks=[seed('deck',i) for i in range(10000)]
assert len(set(decks))==10000
rows=[]
for i in range(shard*1000,shard*1000+1000):
    for seat in (0,1):
        for version in (19,23):
            s=HoldemState.new(decks[i],spec)
            bot.reset(seed('bot',i,seat))
            steps=shove=half=checks=0
            while not s.is_terminal():
                if s.current_player()==seat:
                    u=seed('policy',i,seat,steps)
                    a=move(s,u,version)
                    if i%100==0:
                        d=s.to_dict();cards=d['deck'].copy();j=2*(1-seat);k=s._dealt
                        cards[j],cards[k]=cards[k],cards[j];d['deck']=cards
                        assert move(HoldemState.from_dict(d),u,version)==a
                        checks+=1
                    assert a is not None
                    shove+=int(a.kind=='raise_to' and a.amount+s._street_start[seat]==400)
                    half+=int(a==s.action_menu()[2])
                    s.apply_action(a);steps+=1
                else:
                    s.apply_action(bot.act(s))
            ret=s.returns();assert sum(ret)==0
            rows.append([i,seat,decks[i],version,ret[seat]/2,shove,half,checks])
bot.close()
assert frozen==(digest(actor),manifest['source_commit'])
with open('pairs.csv','w',newline='') as f:csv.writer(f).writerows(rows)
print('BLOCK',shard,[sum(x[4] for x in rows if x[3]==v) for v in (19,23)])
