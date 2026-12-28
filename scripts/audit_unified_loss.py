"""Matched-deal ablation on the previous validation seeds. No deployment policy switching."""
import os,json,hashlib
from pathlib import Path
from collections import Counter
from poker_lab.game import HoldemState,GameSpec
from poker_lab.agents import load_agent
from final_fullgame_adapter import Candidate
from audit_prior_final import PriorFinal
import torch
torch.set_num_threads(1)
j=int(os.environ['BATCH'])
spec=GameSpec(stack=400,small_blind=1,big_blind=2)
path=Path('reference/artifacts/deployment/holdem-ppo.pt').resolve()
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
rival=load_agent(str(path))
class NoValue(PriorFinal):
    def start(self,*args):
        super().start(*args)
        self.value_streets={0,3,4,5}
def make(v,p,block):
    a=Candidate('076' if v=='076' else 'final',f'ext-final-{j}-{block}-{p}')
    if v=='prior':a.bot=PriorFinal(2,f'ext-final-{j}-{block}-{p}')
    if v=='no_value':a.bot=NoValue(2,f'ext-final-{j}-{block}-{p}')
    return a
rows=[]
for block in range(5):
    arms={(v,p):make(v,p,block) for v in ('prior','no_value','final','076') for p in (0,1)}
    for h in range(100):
        i=109000000+j*500+block*100+h
        initial=HoldemState.new(1702600000+i,spec)
        for p in (0,1):
            for v in ('prior','no_value','final','076'):
                a=arms[v,p];s=initial.clone();a.start(p,spec);step=0
                while not s.is_terminal():
                    if s.current_player()==p:
                        m=a.act(s);s.apply_action(m)
                    else:
                        seed=int.from_bytes(hashlib.sha256(f'extfinal/{i}/{p}/{step}'.encode()).digest()[:4],'big')
                        rival.reset(seed);s.apply_slot(int(rival.act(s.observe())));step+=1
                net=s.returns();assert abs(sum(net))<1e-6
                trace=getattr(a.bot,'risk',[])
                rows.append([i,p,v,net[p]/spec.big_blind,trace])
                a.finish(net[p],events=s.history)
    print('audit block',block+1,'rows',len(rows),flush=True)
assert len(rows)==4000
Path('ablation.json').write_text(json.dumps(rows))
