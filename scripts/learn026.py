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
def seed(*x):return int.from_bytes(hashlib.sha256(repr(('Dolly026',*x)).encode()).digest()[:8],'big')%2**32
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

from dolly2_math_core import equity_features,exact_river_equity
from poker_lab.agents import load_agent
import sys,statistics
P=pathlib.Path

def strength(s,n):
    raw=np.asarray(s.raw.information_state_tensor())
    h=tuple(map(int,np.flatnonzero(raw[2:54])))
    b=tuple(map(int,np.flatnonzero(raw[54:106])))
    return exact_river_equity(h,b) if len(b)==5 else float(equity_features(h,b,1,n)[0])

def option(s,u):
    v=Units(s)
    legal=menu(v)
    slot=decide(v,proposal(s,u))
    if legal[slot]!=400 or sum(v._contributions)>80 or 2 not in legal or legal[2]>=400:
        return slot,None
    q=strength(s,512)
    if not s.street:k='pre'+str(int(q>=.76))
    else:k='post'+str(int(q>=.90)+int(q>=.96))
    return slot,k

def policy(s,u,model,mode):
    a,k=option(s,u)
    if k is not None:
        if mode is None:mode=model.get(k,0)
        if mode==1:a=2
        if mode==2:a=1
    return action_for_slot(s,a),mode,k

def adversary(s,i,j,style):
    if style==3:
        bot.reset(seed('rival',i,j))
        s.apply_slot(int(bot.act(s.observe())))
        return
    q=strength(s,96)
    c=s._contributions
    pay=max(c)-c[s.current_player()]
    m=menu(s)
    u=seed('mix',i,j)/2**32
    if pay>=100:
        a=int(q>=(.82,.70,.77,.8,.86)[style]-(.06 if not s.street else 0))
    elif pay and q<max(pay/(sum(c)+pay),(.36,.29,.4,.4,.34)[style]+.055*s.street):
        a=0
    elif 2 in m and (q>.72 or (pay<=2 and u<(.35,.16,.56,.1,.44)[style])):
        a=2
    else:a=1
    s.apply_action(action_for_slot(s,a))

def run(i,seat,style,model,mode=None):
    s=HoldemState.new(1702600000+i,spec)
    first=None
    j=t=0
    while not s.is_terminal():
        if s.current_player()==seat:
            a,mode,k=policy(s,seed('policy',i,seat,t),model,mode)
            if k and first is None:first=k
            s.apply_action(a);t+=1
        else:
            adversary(s,i,j,style);j+=1
    ret=s.returns()
    assert sum(ret)==0
    return first,ret[seat]/2

def ci(x):
    m=statistics.mean(x)
    e=1.96*statistics.stdev(x)/len(x)**.5
    return [m,m-e,m+e]

def collect(stage):
    rows=[]
    for j in range(16):
        rows.extend(json.loads(P(f'data/{stage}-{j}/rows.json').read_text()))
    assert len(rows)==40000 and len(set((r[0],r[1],r[2]) for r in rows))==40000
    return rows

def fit():
    rows=collect('train')
    model={};report={}
    for k in sorted(set(r[3] for r in rows if r[3])):
        y=np.array([r[4:] for r in rows if r[3]==k])
        delta=y[:,1:]-y[:,0,None]
        score=delta.mean(0)-delta.std(0,ddof=1)/len(y)**.5
        model[k]=int(np.argmax(np.r_[0,score])) if len(y)>=100 else 0
        report[k]=dict(n=len(y),mean=y.mean(0).tolist(),score=score.tolist())
    print(model,report)
    P('policy.json').write_text(json.dumps(model))
    P('training.json').write_text(json.dumps(report,indent=2))

def report():
    rows=collect('test')
    out={}
    for style in [3,4]:
        x=[r for r in rows if r[2]==style]
        assert [(r[0],r[1]) for r in x]==[(50000+i,p) for i in range(10000) for p in (0,1)]
        y=np.array([r[4:] for r in x])
        out[style]=dict(net=y.sum(0).tolist(),busts=(y==-200).sum(0).tolist(),
          bb100_delta_ci=ci(((y[:,1]-y[:,0]).reshape(-1,2).mean(1)*100).tolist()),
          changed=int((y[:,1]!=y[:,0]).sum()))
    print(out)
    P('summary.json').write_text(json.dumps(out,indent=2))
    P('all.json').write_text(json.dumps(rows))

if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='fit':fit()
    elif stage=='report':report()
    else:
        shard=int(os.environ['SHARD'])
        rows=[]
        if stage=='train':
            for i in range(2500*shard,2500*(shard+1)):
                seat=i%2;style=i%3
                k,v=run(i,seat,style,{},0)
                vals=[run(i,seat,style,{},m)[1] for m in (1,2)] if k else [v,v]
                rows.append([i,seat,style,k,v,*vals])
        else:
            path=P('reference/artifacts/deployment/holdem-ppo.pt').resolve()
            assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
            bot=load_agent(str(path))
            model=json.loads(P('policy.json').read_text())
            for i in range(50000+625*shard,50000+625*(shard+1)):
                for seat in (0,1):
                    for style in (3,4):
                        k,v=run(i,seat,style,{},0)
                        w=run(i,seat,style,model)[1] if model.get(k,0) else v
                        rows.append([i,seat,style,k,v,w])
        assert digest(actor)==frozen[0]
        P('rows.json').write_text(json.dumps(rows))
        print(stage,shard,len(rows))
