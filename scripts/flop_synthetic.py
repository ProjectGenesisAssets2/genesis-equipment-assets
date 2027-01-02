"""Secondary comparison. Eight independent sessions per configuration."""
import csv
from ev_host import run,fullgame,layout,shard,n,DollyFinal,ContextFinal,Dolly076
from dolly_policy import Policy
from flop_policy import Defense

kind=['stable','changing'][shard//9]
with open(f'synthetic-{shard}.csv','w',newline='') as out:
    writer=None
    for block in range(8):
        bots={'076':Dolly076(n,'matched'),'final':DollyFinal(n,'matched'),
              'context':ContextFinal(n,'matched'),'calibrated':Policy(n,'matched',mode='calibrated'),
              'flop':Defense(n,'matched')}
        for arm in ['calibrated','flop']:bots[arm].acpc_seed=812000000+shard*8+block
        for i in range(125):
            seed=14800000000+10000*shard+250*block+62+i
            stacks,ids,pattern=layout(i,950000+n+9*block)
            if i%25==0:g=fullgame(stacks)
            results={}
            for arm,bot in bots.items():
                r=run(seed,bot,stacks,g,ids,kind)
                results[arm]=r
                row=dict(n=n,kind=kind,block=block,seed=seed,arm=arm,pattern=pattern,
                         edit=int(getattr(bot,'flop_changed',False)),**r)
                if writer is None:
                    writer=csv.DictWriter(out,fieldnames=list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)
            assert len({r['deck'] for r in results.values()})==1
            if n>2:assert results['flop']==results['calibrated']
        print(kind,n,block,flush=True)
