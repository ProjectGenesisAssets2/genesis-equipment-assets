"""Fresh mirrored external comparisons using the same game rules and policy."""
from policy_trial import ARMS,OFFSET,trace,CALIBRATE,CONFIRM
import csv,hashlib,os,time
from pathlib import Path
from g5_match import player,message
from poker_lab.game import HoldemState,GameSpec
from dolly_policy import Policy
import torch
from poker_lab.agents import load_agent

torch.set_num_threads(1)
which=os.environ['MATCH']
assert which in ('holdem','final')
part=int(os.environ['PART'])
assert 0<=part<(40 if CONFIRM else 10)
if which=='holdem':
    path=Path('reference/artifacts/deployment/holdem-ppo.pt').resolve()
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
    opp=load_agent(str(path))
spec=GameSpec()
rows=[]
clock=time.monotonic()
span=15 if CALIBRATE and which=='holdem' else 5
if CONFIRM:
    # Split each independent set of blocks across local processes on the runner.
    span=30 if which=='holdem' else 5
    lane=int(os.environ['LANE'])
    assigned=list(range(part*span,part*span+span))[lane::4]
else:assigned=range(part*span,part*span+span)
for block in assigned:
    for side in (0,1):
        for arm in ARMS:
            a=player('acpc')
            if arm!='acpc':a.bot=Policy(2,'matched',mode=arm)
            a.bot.acpc_seed=OFFSET+(91500000 if which=='holdem' else 91600000)+block*2+side
            if which=='final':other=player('final')
            for i in range(100):
                seed=OFFSET+(8200000000 if which=='holdem' else 8300000000)+block*100+i
                p=(i+side)%2
                s=HoldemState.new(seed,spec)
                a.start(p,spec)
                if which=='final':other.start(1-p,spec)
                j=0
                while not s.is_terminal():
                    if s.current_player()==p:s.apply_action(a.act(s))
                    elif which=='final':s.apply_action(other.act(s))
                    else:
                        opp.reset(int.from_bytes(hashlib.sha256(f'paired17/{seed}/{p}/{j}'.encode()).digest()[:4],'big'))
                        s.apply_slot(int(opp.act(s.observe())))
                        j+=1
                net=s.returns()
                assert sum(net)==0 and abs(net[p])<=20000
                a.bot.observe_public(a.public_events(s))
                a.finish(net[p],events=s.history)
                if which=='final':other.finish(net[1-p],events=s.history)
                pre=message(s,1-p,i).split(':')[3].split('/')[0]
                rows.append(dict(**trace(a.bot),arm=arm,block=block,side=side,seat=p,deal=seed,
                    digest=hashlib.sha256(bytes(s.deck)).hexdigest(),bb=net[p]/100,pre=pre,
                    decisions=sum(e['player']==p for e in s.history),translated=0,
                    edited=int(getattr(a.bot,'edited',False)),probes=int(getattr(a.bot,'probe',None) is not None),
                    action=a.bot.risk[len([x for x in a.bot.risk if x['street']==0])]['slot'] if any(x['street'] for x in a.bot.risk) else -1,
                    first=next((k for k,v in a.bot.elicited[len([x for x in a.bot.risk if x['street']==0]):]),-1)))
    print(which,block,len(rows),time.monotonic()-clock,flush=True)
assert len(rows)==200*len(assigned)*len(ARMS)
dest=f'lane-{lane}.csv' if CONFIRM else f'matches-{which}-{part}.csv'
with open(dest,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
