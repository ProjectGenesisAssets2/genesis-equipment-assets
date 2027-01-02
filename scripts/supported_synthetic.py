"""Secondary comparison. Eight independent sessions per configuration."""
import csv
from ev_host import run,fullgame,layout,shard,n,DollyFinal,ContextFinal,Dolly076
from dolly_policy import Policy
from supported_policy import Supported as Pressure

kind=['stable','changing'][shard//9]
with open(f'synthetic-{shard}.csv','w',newline='') as out:
    writer=None
    for block in range(8):
        bots={'calibrated':Policy(n,'matched',mode='calibrated'),'pressure':Pressure(n,'matched')}
        for arm in ['calibrated','pressure']:bots[arm].acpc_seed=832000000+shard*8+block
        for i in range(125):
            seed=17800000000+10000*shard+250*block+62+i
            stacks,ids,pattern=layout(i,970000+n+9*block)
            if i%25==0:g=fullgame(stacks)
            results={}
            for arm,bot in bots.items():
                r=run(seed,bot,stacks,g,ids,kind)
                results[arm]=r
                row=dict(n=n,kind=kind,block=block,seed=seed,arm=arm,pattern=pattern,
                         edit=len(getattr(bot,'late_pressure_trace',[])),**r)
                if writer is None:
                    writer=csv.DictWriter(out,fieldnames=list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)
            assert len({r['deck'] for r in results.values()})==1
            if n>2:assert results['pressure']==results['calibrated']
        print(kind,n,block,flush=True)
