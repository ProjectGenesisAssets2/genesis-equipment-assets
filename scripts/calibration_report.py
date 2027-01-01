"""Verify deal fingerprints, votes, income and contrasts independently in cents."""
import numpy as np
from scipy.stats import t
from pathlib import Path
from collections import Counter,defaultdict
import random,hashlib,json,csv,math,statistics
from decimal import Decimal
from policy_trial import ARMS,PAIRS,CALIBRATE,CONFIRM
from calibration import posterior,fitted

assert CALIBRATE
report=json.loads(Path('summary.json').read_text())
train=set(Path('frozen/training-decks.txt').read_text().splitlines())
assert len(train)==12000
previous=set()
history=['research/dolly-policy','research/dolly-policy/family','research/dolly-blend']
if CONFIRM:history.append('research/dolly-calibration')
for rel in history:
    for file in Path(rel).glob('paired-*.csv'):
        for r in csv.DictReader(file.open()):
            previous.add(int(r['deal']))
assert len(previous)==(110000 if CONFIRM else 75000)
used={}
pool=defaultdict(dict)
for f in sorted(Path('observations').glob('*.csv')):
    assert report['files'][f.name]==hashlib.sha256(f.read_bytes()).hexdigest()
    ext=f.name.startswith('matches-')
    for row in csv.DictReader(f.open()):
        opp=f.name.split('-')[1] if ext else row['kind']
        block,d,s=map(int,(row['block'],row['deal'],row['seat']))
        if d not in used:
            assert d not in previous
            if ext:deck=np.random.default_rng(d).permutation(52).astype(np.uint8)
            else:
                deck=list(range(52))
                random.Random(f'ev1/2/{d}').shuffle(deck)
            used[d]=hashlib.sha256(bytes(deck)).hexdigest()
        assert used[d]==row['digest'] and used[d] not in train
        value=Decimal(row['bb'])*100
        assert int(value)==value and abs(value)<=20000
        arm=row['arm']
        slot=pool[opp].setdefault((block,d,s),{})
        assert arm not in slot
        slot[arm]=(int(value),int(row['decisions']),int(row['edited']))
        if arm=='calibrated':
            trials,raises=int(row['trials']),int(row['raises'])
            weight=float(row['weight'])
            width=100 if ext else 250
            index=d%width
            side=int(row['side'])
            assert trials==min(48,(index+1-side)//2)
            assert abs(weight-posterior(trials,raises,fitted()))<1e-12
            slot['context']=[trials,raises,weight]
            a,b,k=[int(row[key]) for key in ('ini','rev','selected')]
            assert all(z in (-1,0,1,2) for z in (a,b,k))
            assert k in (-1,a,b) and int(row['edited'])==int(k!=-1)
            if k>=0:assert int(row['action'])==k
            source=('no_flop' if int(row['first'])<0 else 'consensus' if a==b==-1 else
                    'acpc' if k==-1 else 'both' if k==a==b else 'memory' if k==a else 'family')
            assert source==row['source']
            slot['vote']=[a,b,k,source]
assert len(used)==len(set(used.values()))==(50000 if CONFIRM else 35000)
extra={'training_decks':len(train),'test_decks':len(used),'breakdown':{},'weighted':{}}
deltas=defaultdict(list)
for opp,items in pool.items():
    metric=report['results'][opp]
    out=extra['breakdown'][opp]={}
    counts=Counter()
    signed=Counter()
    byseat={a:[[],[]] for a in ARMS}
    sums={a:defaultdict(list) for a in ARMS}
    weights=[]
    with open(f'paired-{opp}.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['block','deal','seat']+[a+'_'+c for a in ARMS for c in ['centibb','decisions','edited']]+['initial','revision','chosen','source','trials','raises','weight'])
        for (block,d,s),p in sorted(items.items()):
            a,b,k,source=p['vote']
            counts[source]+=1
            signed[source]+=p['calibrated'][0]-p['blend'][0]
            weights.append(p['context'][2])
            for arm in ARMS:
                value=p[arm][0]
                byseat[arm][s].append(value)
                sums[arm][block].append(value)
            w.writerow([block,d,s]+[x for arm in ARMS for x in p[arm]]+p['vote']+p['context'])
    rates={}
    for arm in ARMS:
        scores=byseat[arm][0]+byseat[arm][1]
        ref=metric[arm]
        assert len(scores)==ref['hands'] and sum(scores)/100==ref['net']
        assert sum(max(0,v) for v in scores)/100==ref['gross_won']
        assert -sum(min(0,v) for v in scores)/100==ref['gross_lost']
        assert sum(v<=-3000 for v in scores)==ref['loss30'] and scores.count(-20000)==ref['stacks']
        out[arm]=dict(zip(('BB','BTN'),map(statistics.mean,byseat[arm])))
        rates[arm]=[statistics.mean(sums[arm][i]) for i in range(ref['blocks'])]
    out['count']=dict(counts)
    out['mean_weight']=statistics.mean(weights)
    out['difference_bb']={k:v/100 for k,v in signed.items()}
    for a,b in PAIRS:
        k=a+'-'+b
        diff=np.subtract(rates[a],rates[b])
        m=float(diff.mean())
        v=float(diff.var(ddof=1)/len(diff))
        half=t.ppf(.975,len(diff)-1)*math.sqrt(v)
        assert np.max(np.abs(np.array([m,m-half,m+half])-metric[k]))<.000006
        deltas[k].append((m,v,len(diff)))
for k,groups in deltas.items():
    assert len(groups)==5
    m=sum(x for x,v,n in groups)/5
    var=sum(v for x,v,n in groups)/25
    df=var**2/sum((v/25)**2/(n-1) for x,v,n in groups)
    h=t.ppf(1-.05/8,df)*math.sqrt(var)
    extra['weighted'][k]=[round(y,5) for y in (m,m-h,m+h)]
extra['primary']=report['results']['holdem']['calibrated-blend'][1]>0
extra['retained']=report['results']['final']['calibrated-blend'][1]>-10
extra['superiority']=extra['primary'] and extra['retained'] and all(x[1]>0 for x in extra['weighted'].values())
print(extra)
Path('comparison.json').write_text(json.dumps(extra,indent=2,sort_keys=True))
