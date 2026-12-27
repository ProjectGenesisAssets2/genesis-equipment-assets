import json,math
from pathlib import Path
from statistics import mean,stdev
def stats(x,blocks):
    z=[mean(x[i:i+blocks])*100 for i in range(0,len(x),blocks)]
    m=mean(x)*100
    hw=2.1*stdev(z)/math.sqrt(len(z)) if len(z)>1 else None
    return dict(n=len(x),netBB=sum(x),bb100=m,ci95_approx=[m-hw,m+hw] if hw is not None else None,win_rate=sum(y>0 for y in x)/len(x),gross_won=sum(max(0,y) for y in x),gross_lost=sum(min(0,y) for y in x))
data={}
for j in range(5):
    rows=json.loads(Path(f'holdem-final-{j}/holdem-final.json').read_text())
    assert len(rows)==2000
    for i,p,v,x,actions,allin,lat in rows:
        assert 98000000+j*500<=i<98000000+(j+1)*500 and (i,p,v) not in data
        data[i,p,v]=x
out={}
for v in ('076','040'):
    x=[data[i,p,v] for i in range(98000000,98002500) for p in (0,1)]
    out[v]=stats(x,200)
out['paired_delta']=stats([data[i,p,'076']-data[i,p,'040'] for i in range(98000000,98002500) for p in (0,1)],200)
print('EXTERNALHOLDEM'+json.dumps(out))
Path('holdem-summary.json').write_text(json.dumps(out,indent=2))
