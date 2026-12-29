"""Each alternative changes one decision of 076, reusing the same deck and prefix."""
from ev_host import *
import copy

def generate():
    records=[]
    for block in range(12):
        a=Dolly076(n,'train')
        regime=['stable','changing'][shard//9]
        for j in range(250):
            h=250*block+j
            i=10**9+10000*shard+h
            stacks,ids,_=layout(h,shard+42000)
            if j%25==0:g=fullgame(stacks)
            before=copy.deepcopy(a)
            obs=[]
            result=run(i,a,stacks,g,ids,regime,obs)
            for idx,(x,menu,sunk) in enumerate(obs,1):
                base=x[0]
                outcomes={base:result['bb']}
                for m,t in menu.items():
                    if m==base:continue
                    if m==0:
                        outcomes[m]=-sunk/2
                    else:
                        alt=run(i,copy.deepcopy(before),stacks,g,ids,regime,override=(idx,m,t))
                        assert alt['deck']==result['deck']
                        outcomes[m]=alt['bb']
                records.append([i,idx,x,outcomes])
        print(shard,block,len(records),flush=True)
    Path(f'train-{shard}.json').write_text(json.dumps(records,allow_nan=False))
if __name__=='__main__':generate()
