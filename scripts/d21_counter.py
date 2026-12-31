"""Post-freeze stress test. Searches never update Dolly or select a checkpoint."""
import csv,json,random,statistics,hashlib
from pathlib import Path
from ev_host import n,shard,run,fullgame,layout
from d21_arena import Opponent,genome,mutate
from d21_arms import ARMS

agents=('downside','d21')
rng=random.Random(57000+n)
pool=[genome(rng) for _ in range(5)]


def compare(g,arm,stage,blocks):
    rival=Opponent(g,namespace='counter-'+str(stage))
    rows=[]
    for block in range(blocks):
        a=ARMS[arm](n,'paired')
        for h in range(100):
            deal=4320000000+shard*100000+stage*10000+block*100+h
            stacks,ids,_=layout(h,800000+stage*1000+block*10+shard)
            if n==2:stacks=[400,400]
            if h%25==0:game=fullgame(stacks)
            r=run(deal,a,stacks,game,ids,rival)
            rows.append(dict(deal=deal,seat=r['seat'],block=block,n=n,deck=r['deck'],
                             arm=arm,bb=r['bb'],stack=r['loss_stack']))
    return rows


ranking={}
out=[]
for target in agents:
    candidates=pool
    chain=[]
    for stage in (0,1):
        results=[]
        for g in candidates:
            rows=compare(g,target,stage,2)
            score=100*statistics.mean(max(-20,min(20,x['bb'])) for x in rows)
            results.append(dict(genes=g,score=score))
        results.sort(key=lambda s:s['score'])
        chain.append(results)
        leaders=[r['genes'] for r in results[:2]]
        # Same mutations against each target conditional on the rank of parents.
        r=random.Random(48000+n)
        candidates=leaders+[mutate(leaders,r) for _ in range(3)]
    ranking[target]=chain
    for arm in agents:
        for row in compare(leaders[0],arm,2,12):
            out.append(dict(target=target,**row))
    print(n,target,chain[-1][0],flush=True)
assert len(out)==4800
for h in range(1200):
    assert len({(r['deck'],r['seat']) for r in out[h::1200]})==1
Path(f'response-{shard}.json').write_text(json.dumps(ranking,indent=2))
with open(f'response-{shard}.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)