"""Complete separate sessions with endogenous public history for every arm."""
from policy_trial import ARMS,OFFSET,trace
import csv, os
from ev_host import fullgame, run, n
from dolly_policy import Policy
from dolly_acpc import Academic

assert n==2
part=int(os.environ['PART'])
assert 0<=part<10
stacks=[400]*n
game=fullgame(stacks)
rows=[]
for k,kind in enumerate(('stable','changing','unseen')):
    for block in (2*part,2*part+1):
        offset=OFFSET+8400000000+1000000*k+block*250
        for arm in ARMS:
            a=Academic(2,'heldout') if arm=='acpc' else Policy(2,'heldout',mode=arm)
            a.acpc_seed=OFFSET+91700000+k*1000+block
            for j in range(250):
                ids=['D',f'P{50000+block}'][::1 if j%2==0 else -1]
                r=run(offset+j,a,stacks,game,ids,kind)
                assert a.supervised and a.observed and r['decisions']==len(a.elicited)
                pre=sum(x['street']==0 for x in a.risk)
                rows.append(dict(**trace(a),kind=kind,arm=arm,block=block,side=0,seat=r['seat'],deal=offset+j,
                    digest=r['deck'],bb=r['bb'],pre=str(a.elicited[:pre]),decisions=r['decisions'],
                    edited=int(getattr(a,'edited',False)),probes=int(getattr(a,'probe',None) is not None),
                    action=a.risk[pre]['slot'] if pre<len(a.risk) else -1,
                    first=a.elicited[pre][0] if pre<len(a.elicited) else -1))
assert len(rows)==1500*len(ARMS)
with open(f'sim-{part}.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
