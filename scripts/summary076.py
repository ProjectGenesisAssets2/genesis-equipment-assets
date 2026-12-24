from statistics import mean,stdev
from collections import defaultdict
from pathlib import Path
import math,json,csv
def metrics(rows):
    assert len(rows)==5000
    x=[v for p,v in rows]
    z=[mean(x[i:i+200]) for i in range(0,5000,200)]
    h=2.064*stdev(z)/5
    return dict(n=len(x),net=sum(x),gross=sum(max(v,0) for v in x),loss=sum(min(v,0) for v in x),bb100=mean(x),ci=[mean(x)-h,mean(x)+h],seats=[sum(v for p,v in rows if p==i) for i in range(2)],blocks=[mean(x[i:i+1000]) for i in range(0,5000,1000)],trim=mean(sorted(x)[5:-5]),bust=x.count(-20000),full=x.count(20000))
if __name__=='__main__':
    d=defaultdict(list)
    lat=defaultdict(list)
    with open('hands.csv','w') as fh,open('actions.csv','w') as fa:
        w=csv.writer(fh);a=csv.writer(fa)
        w.writerow(['seed_index','seat','bot','rival','net_F'])
        a.writerow(['seed_index','bot','rival','actor','street','kind','amount','ms','paid0','paid1'])
        for j in range(25):
            rows=json.loads(Path(f'duel076-{j}/rows.json').read_text())
            assert len(rows)==1000
            for k,(i,p,v,r,x,log) in enumerate(rows):
                assert i==86000000+j%5*1000+k and p==k%2 and abs(x)<=20000
                d[v+'-'+r].append((p,x))
                w.writerow([i,p,v,r,x])
                for seat,st,m,to,dt,c in log:
                    lat[v if seat==p else r].append(dt)
                    a.writerow([i,v,r,seat,st,m,to,dt,*c])
    assert len(d)==5
    out={k:metrics(v) for k,v in d.items()}
    for k in ['040','066']:
        x=d['071-HoldemBot'];y=d[k+'-HoldemBot']
        out['effect-'+k]=metrics([(p,a-b) for (p,a),(_,b) in zip(x,y)])
    print('DUEL076'+json.dumps(dict(results=out,latency={k:[sorted(v)[int(len(v)*p)] for p in (.5,.95,.99)] for k,v in lat.items()})))
