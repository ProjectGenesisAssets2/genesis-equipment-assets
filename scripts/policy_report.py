"""Audit pairings and compute intervals with one observation per independent block."""
from pathlib import Path
from collections import defaultdict, Counter
from statistics import mean, stdev
from policy_trial import MAIN,CONTROL,ARMS,PAIRS,OFFSET,CALIBRATE,CONFIRM
import csv, sys, json, hashlib, math
from scipy.stats import t

def stats(v):
    m=mean(v)
    w=t.ppf(.975,len(v)-1)*stdev(v)/math.sqrt(len(v))
    return [round(x,5) for x in (m,m-w,m+w)]

root=Path(sys.argv[1])
files=sorted(root.glob('*.csv'))
assert len(files)==30 and len(list(root.glob('check-*.json')))==9
out={'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*')) if p.is_file()},
     'regression':[],'results':{}}
for n in range(2,11):
    item=json.loads((root/f'check-{n}.json').read_text())
    assert item['seats']==n and item['stable']==item['changing']==64 and item['active']+item['equivalent']==128
    out['regression'].append(item)
data=defaultdict(lambda:defaultdict(dict))
arms=ARMS
for path in files:
    for r in csv.DictReader(path.open()):
        kind=r.get('kind',path.name.split('-')[1])
        key=tuple(int(r[col]) for col in ['block','side','deal'])
        arm=r['arm']
        assert arm in arms and arm not in data[kind][key]
        data[kind][key][arm]=r
assert set(data)=={'holdem','final','stable','changing','unseen'}
decks=set()
blocks=[]
for kind in ('holdem','final','stable','changing','unseen'):
    ext=kind in ('holdem','final')
    size,count=(200,50) if ext else (250,20)
    if CALIBRATE and kind=='holdem':count=300 if CONFIRM else 150
    start=OFFSET+{'holdem':8200000000,'final':8300000000,'stable':8400000000,
           'changing':8401000000,'unseen':8402000000}[kind]
    assert len(data[kind])==size*count
    for (block,side,deal),p in sorted(data[kind].items()):
        width=100 if ext else 250
        ix=deal-start-width*block
        assert 0<=block<count and 0<=ix<width and 0<=side<=int(ext)
        assert set(p)==set(arms)
        a=p['acpc']
        assert len(a['digest'])==64 and int(a['seat'])==(side+ix)%2
        if side:
            assert a['digest']==data[kind][block,0,deal]['acpc']['digest']
        else:
            assert a['digest'] not in decks
            decks.add(a['digest'])
        for arm,r in p.items():
            assert abs(float(r['bb']))<=200 and r['digest']==a['digest'] and r['seat']==a['seat']
            assert int(r['edited'])<=int(r['probes'])<=1 and r['edited'] in ('0','1')
            if arm!='acpc':assert int(r['probes'])==int(int(r['first'])>=0)
            if kind!='final' or ix==0:
                assert r['pre']==a['pre'] and r['first']==a['first']
                if not int(r['edited']):assert r['bb']==a['bb']
    current=out['results'][kind]=dict()
    values={}
    for arm in arms:
        sums=defaultdict(list)
        rows=[p[arm] for _,p in sorted(data[kind].items())]
        for r in rows:sums[int(r['block'])].append(float(r['bb']))
        assert all(len(sums[b])==size for b in range(count))
        bb=[float(r['bb']) for r in rows]
        values[arm]=[100*sum(sums[b])/size for b in range(count)]
        current[arm]=dict(hands=len(bb),blocks=count,net=round(sum(bb),3),gross_won=round(sum(x for x in bb if x>0),3),
            gross_lost=round(-sum(x for x in bb if x<0),3),loss30=sum(x<=-30 for x in bb),stacks=bb.count(-200.),
            decisions=sum(int(r['decisions']) for r in rows),probes=sum(int(r['first'])>=0 for r in rows),
            edits=sum(int(r['edited']) for r in rows),rate_ci=stats(values[arm]),
            transitions=dict(Counter(r['first']+'->'+r['action'] for r in rows if int(r['edited']))))
    for b in range(count):blocks.append(dict(opponent=kind,block=b,hands=size,**{a:round(values[a][b],6) for a in arms}))
    for left,right in PAIRS:
        current[left+'-'+right]=stats([a-b for a,b in zip(values[left],values[right],strict=True)])
    print(kind,current)
hold=out['results']['holdem']
if MAIN not in ('blend','calibrated'):out['advance']=bool(hold[MAIN+'-acpc'][1]>0 and out['results']['final'][MAIN+'-acpc'][0]>=0)
if MAIN not in ('blend','calibrated'):out['memory_supported']=bool(hold[MAIN+'-'+CONTROL][1]>0)
assert len(decks)==(50000 if CONFIRM else 35000 if CALIBRATE else 25000)
out['distinct_deals']=len(decks)
Path('summary.json').write_text(json.dumps(out,sort_keys=True,indent=2))
with open('blocks.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(blocks[0]))
    w.writeheader()
    w.writerows(blocks)
