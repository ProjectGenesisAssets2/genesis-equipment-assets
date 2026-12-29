"""Recompute paired estimates only from complete test files."""
from collections import defaultdict
from pathlib import Path
from statistics import mean, variance
import json, csv, math
from scipy.stats import t

def interval(series):
    # Exactly balanced strata, independent memory blocks nested within strata.
    components=[variance(z)/len(z) for z in series]
    mu=mean(mean(z) for z in series)
    var=sum(components)
    if not var:return [mu,mu,mu]
    df=var**2/sum(v*v/(len(z)-1) for v,z in zip(components,series))
    half=float(t.ppf(.975,df))*math.sqrt(var)/len(series)
    return [mu,mu-half,mu+half]

def summary(rows):
    arms=sorted(set(r['arm'] for r in rows))
    groups=defaultdict(list)
    cells=sorted(set(r['cell'] for r in rows))
    for r in rows:groups[r['arm'],r['cell'],r['block']].append(r)
    means={}
    out={}
    for arm in arms:
        vals=[r for r in rows if r['arm']==arm]
        bb=[v['bb'] for v in vals]
        means[arm]=[[100*mean(r['bb'] for r in groups[arm,cell,k])
                     for k in range(50 if cell=='holdem' else 12)] for cell in cells]
        out[arm]=dict(hands=len(bb),net=sum(bb),bb100_ci=interval(means[arm]),
                      gross_won=sum(x for x in bb if x>0),gross_lost=-sum(x for x in bb if x<0),
                      large=sum(x<=-30 for x in bb),stack=sum(v['loss_stack'] for v in vals),
                      decisions=sum(v['decisions'] for v in vals),changes=sum(v['changes'] for v in vals),
                      jams=sum(v['jam'] for v in vals),integer_bb100=100*mean(v['integer_bb'] for v in vals))
    for arm in arms:
        if arm=='ev':continue
        out[arm]['ev_minus_arm_ci']=interval([[x-y for x,y in zip(a,b,strict=True)]
                        for a,b in zip(means['ev'],means[arm],strict=True)])
        out[arm]['ev_minus_arm_stacks_per_100_ci']=interval([
            [100*mean(x['loss_stack']-y['loss_stack'] for x,y in
                zip(groups['ev',cell,k],groups[arm,cell,k],strict=True))
             for k in range(50 if cell=='holdem' else 12)] for cell in cells])
    return out

def read_panels():
    digests=set()
    for s in range(27):
        reg=['stable','changing','unseen'][s//9]
        with open(f'panel-{s}.csv') as f:
            it=csv.DictReader(f)
            for j in range(3000):
                for arm in ('ev','original','076','final','context'):
                    row=next(it)
                    i=2100000000+10000*s+j
                    assert (int(row['deal']),row['arm'],int(row['block']),row['regime'],int(row['n']))==(i,arm,j//250,reg,2+s%9)
                    if arm=='ev':
                        digest=row['deck']
                        assert digest not in digests
                        digests.add(digest)
                    assert digest==row['deck']
                    yield dict(arm=arm,regime=reg,cell=s,block=j//250,bb=float(row['bb']),
                               integer_bb=float(row['integer_bb']),**{k:int(row[k]) for k in ('loss_stack','decisions','changes','jam')})
            assert next(it,None) is None
    assert len(digests)==81000

def read_external():
    for j in range(10):
        data=json.loads(Path(f'holdem-{j}.json').read_text())
        assert len(data)==4000
        for index,(i,p,v,bb,acts,jams,edits) in enumerate(data):
            assert i==241000000+j*500+index//8 and p==(index//4)%2 and v==('ev','original','final','076')[index%4]
            yield dict(cell='holdem',block=(i-241000000)//100,arm=v,bb=bb,decisions=acts,changes=edits,
                       jam=jams,loss_stack=int(bb==-200),integer_bb=bb)

if __name__=='__main__':
    rows=list(read_panels())
    result={'primary':summary([r for r in rows if r['cell']<18])}
    for regime in ('stable','changing','unseen'):
        result[regime]=summary([r for r in rows if r['regime']==regime])
    result['holdem']=summary(list(read_external()))
    for name,v in result.items():print(name,json.dumps(v))
    for s in range(27):
        result[str(s)]=summary([r for r in rows if r['cell']==s])
    Path('results.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    with open('results.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['panel','arm','hands','bb100','low','high','delta_ev','low_delta','high_delta','large','stack','jams','decisions','changes'])
        for key,d in result.items():
            for arm,v in d.items():
                w.writerow([key,arm,v['hands'],*v['bb100_ci'],*v.get('ev_minus_arm_ci',['']*3),
                            v['large'],v['stack'],v['jams'],v['decisions'],v['changes']])
