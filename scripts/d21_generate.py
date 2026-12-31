"""Fit the public observation likelihoods, then match full continuations by deal."""
from d21_search import batch,n,run,layout,fullgame
from d21_arena import Opponent,genome
from dolly21 import Collector
import random, copy, json, hashlib
from pathlib import Path

def combine():
    result={}
    searches=[]
    for j in range(20):
        data=json.loads(Path(f'scout-{j}.json').read_text())
        assert data['batch']==j
        searches.append(data)
        for k,ns in data['counts'].items():
            a=result.setdefault(k,[0]*5)
            result[k]=[x+y for x,y in zip(a,ns)]
    Path('dolly21-range.json').write_text(json.dumps(result,sort_keys=True,separators=(',',':')))
    return searches


def generate():
    searches=combine()
    rng=random.Random(741001+batch)
    rows=[]
    for block in range(12):
        family=block%3
        if family==0:
            genes=searches[batch]['elite'][(block//3)%3]
            rival=Opponent(genes,namespace='roll')
        elif family==1:
            rival=Opponent(genome(rng),namespace='wide')
        else:
            rival='changing' if (batch+block//3)%2 else 'stable'
        a=Collector(n,'train')
        for j in range(200):
            deal=4100000000+batch*10000+block*200+j
            stacks,ids,_=layout(j,600000+batch*20+block)
            if batch<8:stacks=[400]*n
            if j%25==0:game=fullgame(stacks)
            a.records=[]
            before=copy.deepcopy(a)
            result=run(deal,a,stacks,game,ids,rival)
            labels=[]
            for idx,x,menu in a.records:
                base=x[0]
                rewards={base:result['bb']}
                for choice in menu:
                    if choice==base:continue
                    if choice==0:
                        rewards[0]=-x[14]
                    else:
                        trial=copy.deepcopy(before)
                        trial.override=(idx,choice)
                        alt=run(deal,trial,stacks,game,ids,rival)
                        assert trial.used21 and alt['deck']==result['deck']
                        rewards[choice]=alt['bb']
                if 0 in menu:assert rewards[0]==-x[14]
                labels.append((idx,x,rewards))
            rows.append([deal,family,result['deck'],result['bb'],labels])
        print('block',batch,block,len(rows),flush=True)
    out=Path(f'paired-{batch}.json')
    out.write_text(json.dumps(rows,separators=(',',':'),allow_nan=False))
    print('done',hashlib.sha256(out.read_bytes()).hexdigest())


if __name__=='__main__':generate()
