import csv,hashlib,json,os,pathlib
import torch,numpy as np
from open_spiel.python.pytorch import deep_cfr as dc

from poker_lab.game import HoldemState,GameSpec
from dolly2_math_core import tensor_features
from dolly2_fullgame_bridge import compact_tensor,menu,action_for_slot
from dolly2_risk019 import choose
from dolly2_risk023 import decide

torch.set_num_threads(1)
spec=GameSpec(stack=400,small_blind=1,big_blind=2)
actor=dc.MLP(187,[128,128],4,torch.nn.Softmax(dim=-1),923900)
with np.load('research/dolly2-017/evaluation-inputs/actor-8.npz',allow_pickle=False) as z:
    actor.load_state_dict({k:torch.from_numpy(z[k].copy()) for k in z.files})
actor.eval()
def digest(net):
    h=hashlib.sha256()
    for k,v in net.state_dict().items():h.update(k.encode());h.update(v.detach().numpy().tobytes())
    return h.hexdigest()
frozen=digest(actor) ,
assert frozen[0]=='f89bb03d525d809b71eedd66807bc210ea51230ae72b00c9cac63fc8cd3b1d39'
def seed(*x):return int.from_bytes(hashlib.sha256(repr(('Dolly025',*x)).encode()).digest()[:8],'big')%2**32
def proposal(s,u):
    data=compact_tensor(s)
    data[152:]/=s.spec.big_blind/2
    x=tensor_features(data,2,64)
    x[2:106]=0
    with torch.no_grad():p=actor(torch.from_numpy(x)[None])[0].numpy().astype(float)
    p[[i for i in range(4) if i not in menu(s)]]=0
    return int(np.random.default_rng(u).choice(4,p=p/p.sum()))
from fractions import Fraction
from poker_lab.slumbot import encode_action,ENDPOINTS,SLUMBOT_SPEC
from poker_lab.slumbot_benchmark import post_json,_validate_response,_statistics
from urllib.error import HTTPError,URLError
import time

class Units:
    def __init__(self,s):
        self.raw,self.history,self.street=s.raw,s.history,s.street
        self.current_player=s.current_player
        self.scale=s.spec.big_blind//2
        self._contributions=[Fraction(x,self.scale) for x in s._contributions]
        self.legal=s._legal()
    def _legal(self):
        f,c,l,h=self.legal
        return f,c,None if l is None else Fraction(l,self.scale),None if h is None else Fraction(h,self.scale)

def play(s,u):
    view=Units(s)
    assert menu(view).keys()==menu(s).keys()
    slot=decide(view,proposal(s,u))
    return action_for_slot(s,slot)

for i in range(12):
    small,large=[HoldemState.new(i,x) for x in (spec,SLUMBOT_SPEC)]
    j=0
    while not small.is_terminal():
        u=seed('check',i,j)
        a=action_for_slot(small,decide(small,proposal(small,u)))
        b=play(large,u)
        assert a.kind==b.kind and (a.amount or 0)*50==(b.amount or 0)
        small.apply_action(a);large.apply_action(b);j+=1
    assert large.is_terminal()
print('Scale checks passed')
hands=[]
token=None
def request(kind,payload):
    time.sleep(.5)
    try:return post_json(ENDPOINTS[kind],payload)
    except HTTPError as e:
        print(kind,'HTTP',e.code);raise
    except URLError as e:
        print(kind,type(e.reason).__name__,getattr(e.reason,'errno',None));raise
try:
    for i in range(25):
        r=request('new_hand',{'token':token} if token else {})
        prev=sent=street=None
        for j in range(32):
            s=_validate_response(r,prev,sent,street)
            token=r.get('token',token)
            assert token
            if r.get('winnings') is not None:
                hands.append(dict(hand=i,client_pos=r['client_pos'],winnings_chips=r['winnings'],action=r['action']))
                print(i,r['client_pos'],r['winnings'])
                break
            a=play(s,seed('live',i,j))
            sent=encode_action(a,facing_bet=s._contributions[s.current_player()]<max(s._contributions))
            prev,street=r,s.street
            r=request('act',{'token':token,'incr':sent})
        else:raise ValueError('Action limit')
finally:
    print(_statistics(hands))
    pathlib.Path('pilot025.json').write_text(json.dumps(dict(hands=hands,stats=_statistics(hands))))
assert len(hands)==25 and digest(actor)==frozen[0]
