"""Two generations of best-response search against the frozen incumbent."""
import os
batch=int(os.environ['BATCH'])
os.environ['SHARD']=str(max(0,batch-11))
from d21_arena import Opponent, genome, mutate
from ev_host import n,run,layout,fullgame
from dolly_ev import Downside
import json,random,statistics
from pathlib import Path


def table(h,batch):
    stacks,ids,_=layout(h,411000+batch)
    if batch<8:stacks=[400]*n
    return stacks,ids


def trial(genes,round_id,counts):
    rival=Opponent(genes,counts)
    balances=[]
    for j in range(200):
        if j%100==0:
            a=Downside(n,'train')
        stacks,ids=table(j,batch)
        if j%25==0:game=fullgame(stacks)
        deal=4000000000+100000*batch+1000*round_id+j
        balances.append(run(deal,a,stacks,game,ids,rival)['bb'])
    # Temper lucky outliers in adversary selection. Use raw payoffs in the final tests.
    return [statistics.mean(balances)*100,
            statistics.mean(max(-20,min(20,z)) for z in balances)*100]


def main():
    rng=random.Random(23005+batch)
    pool=[genome(rng) for _ in range(8)]
    trace=[]
    counts={}
    for r in (0,1):
        candidates=[]
        for g in pool:
            pay,score=trial(g,r,counts)
            candidates.append(dict(genes=g,bb100=pay,score=score))
        candidates.sort(key=lambda z:z['score'])
        trace.append(candidates)
        parents=[c['genes'] for c in candidates[:3]]
        pool=parents[:2]+[mutate(parents,rng) for _ in range(6)]
        print('round',r,n,candidates[0],flush=True)
    Path(f'scout-{batch}.json').write_text(json.dumps(dict(batch=batch,n=n,trace=trace,
        elite=parents,counts=counts),allow_nan=False))


if __name__=='__main__':
    main()
