"""External frozen HoldemBot model; mirrored public deals, fresh seed range."""
import os,json,hashlib,time
from pathlib import Path
from poker_lab.game import HoldemState,GameSpec
from poker_lab.agents import load_agent
from ev_bridge import make
import torch
torch.set_num_threads(1)
j=int(os.environ['BATCH'])
spec=GameSpec(stack=400,small_blind=1,big_blind=2)
path=Path('reference/artifacts/deployment/holdem-ppo.pt').resolve()
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
rival=load_agent(str(path))
rows=[]
for block in range(5):
    arms={(v,p):make(v,f'ext-final-{j}-{block}-{p}') for v in ('downside','original','final','076') for p in (0,1)}
    for h in range(100):
        i=241000000+j*500+block*100+h
        initial=HoldemState.new(1702600000+i,spec)
        for p in (0,1):
            for v in ('downside','original','final','076'):
                a=arms[v,p];s=initial.clone();a.start(p,spec)
                step=0;actions=0;allin=0;lat=[]
                while not s.is_terminal():
                    if s.current_player()==p:
                        t=time.perf_counter_ns();m=a.act(s);lat.append((time.perf_counter_ns()-t)/1e6)
                        if m.kind=='raise_to' and m.amount+s._street_start[p]==spec.stack:allin+=1
                        s.apply_action(m);actions+=1
                    else:
                        seed=int.from_bytes(hashlib.sha256(f'evhold/{i}/{p}/{step}'.encode()).digest()[:4],'big')
                        rival.reset(seed);slot=int(rival.act(s.observe()));s.apply_slot(slot);step+=1
                net=s.returns()
                assert abs(sum(net))<1e-6 and abs(net[p])<=spec.stack
                a.finish(net[p],events=s.history)
                rows.append([i,p,("ev" if v=="downside" else v),net[p]/spec.big_blind,actions,allin,len([e for e in getattr(a.bot,'risk',[]) if e['reason']!='unchanged'])])
    print('block',block+1,'rows',len(rows),flush=True)
assert len(rows)==4000
Path(f'holdem-{j}.json').write_text(json.dumps(rows))
