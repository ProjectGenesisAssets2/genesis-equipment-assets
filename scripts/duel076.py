from train071 import *
from learn026 import adversary
import time
params=json.loads(Path('research/dolly2-071/policy071.json').read_text())['params']
j=int(os.environ['BATCH'])
v,w=[('071','040'),('071','066'),('071','HoldemBot'),('066','HoldemBot'),('040','HoldemBot')][j//5]
def make(x,name):
    return RC() if x=='040' else None if x=='HoldemBot' else agent071(name,params if x=='071' else x)
rows=[]
for block in range(j%5*5,j%5*5+5):
    name='final076-'+str(block)
    a,b=make(v,name),make(w,name+'-opp')
    for h in range(200):
        i=86000000+block*200+h
        p=h%2
        s=HoldemState.new(1702600000+i,spec)
        for agent,seat,kind in [(a,p,v),(b,1-p,w)]:
            if kind=='040':agent.table.begin(seat,[spec.stack]*2,spec.big_blind)
            elif agent:agent.begin()
        step=0
        log=[]
        while not s.is_terminal():
            seat=s.current_player()
            agent=a if seat==p else b
            if agent is None:
                adversary(s,i,step,3)
                step+=1
            else:
                t=time.perf_counter_ns()
                m=agent.act(s)
                dt=(time.perf_counter_ns()-t)/1e6
                log.append([seat,s.street,m.kind,m.amount if m.kind=='raise_to' else 0,dt,list(map(int,s._contributions))])
                s.apply_action(m)
        assert sum(s.returns())==0
        for agent,seat,kind in [(a,p,v),(b,1-p,w)]:
            if kind=='040':agent.table.finish(s.returns()[seat])
            elif agent:
                if kind=='071':agent.observe071(seat,s.history)
                agent.finish(s.returns()[seat]/spec.big_blind)
        rows.append([i,p,v,w,int(100*s.returns()[p]/spec.big_blind),log])
assert len(rows)==1000
Path('rows.json').write_text(json.dumps(rows))
