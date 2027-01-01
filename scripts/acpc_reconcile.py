"""Reconcile all 70 original ZIPs with the predeclared matched-deck protocol."""
from pathlib import Path
import json,hashlib,zipfile,csv,io,math,statistics,re,sys,subprocess,os
from collections import defaultdict,Counter
from decimal import Decimal
from scipy.stats import t
import numpy as np

folder=Path('research/dolly-acpc')
sources=json.loads((folder/'evidence.json').read_text())
assert len(sources)==70
starts={'g5':6200000000,'holdem':6300000000,'final':6400000000}
sizes={'g5':25,'holdem':50,'final':50}
arms=('robust','acpc')
if '--fetch' in sys.argv:
    repo=os.environ['GITHUB_REPOSITORY']
    seen=set()
    for item in sources.values():
        def gh(path):
            return subprocess.check_output(['gh','api',f'repos/{repo}/actions/{path}'],timeout=60)
        run=item['run']
        if run not in seen:
            r=json.loads(gh(f'runs/{run}'))
            assert r['conclusion']=='success' and r['head_sha']==item['commit'] and r['head_branch']=='research-dolly-acpc-20261231'
            seen.add(run)
    for name,item in sources.items():
        buf=gh(f"artifacts/{item['id']}/zip")
        assert hashlib.sha256(buf).hexdigest()==item['sha256']
        Path(f'acres-{name}.zip').write_bytes(buf)
def interval(vals):
    m=statistics.mean(vals)
    r=float(t.ppf(.975,len(vals)-1))*statistics.stdev(vals)/math.sqrt(len(vals))
    return dict(mean=m,lo=m-r,hi=m+r)
def metric(h):
    value=int(Decimal(h['bb'])*100)
    assert Decimal(h['bb'])*100==value and abs(value)<=20000
    assert int(h['translated']) in [0,1]
    decisions=int(h['decisions'])
    assert int(h.get('supervised',0))==(decisions if h['arm']=='acpc' else 0)
    return value
def summarize(rows):
    vals=list(map(metric,rows))
    b=[h['pre'] for h in rows if h['seat']=='1']
    earned=sum(max(v,0) for v in vals)
    lost=-sum(min(v,0) for v in vals)
    assert earned-lost==sum(vals)
    return dict(hands=len(rows),net=sum(vals)/100,won=earned/100,lost=lost/100,
        bb100=sum(vals)/len(rows),large=sum(v<=-3000 for v in vals),stacks=vals.count(-20000),
        decisions=sum(int(h['decisions']) for h in rows),all_in_calls_translated=sum(int(h['translated']) for h in rows),
        btn=len(b),limps=sum(p.startswith('c') for p in b),limp_raise_call=sum(p.startswith('cr300c') for p in b),
        open2=sum(re.match(r'r200(?!\d)',p)!=None for p in b),openjam=sum(p.startswith('r20000') for p in b))
by=defaultdict(dict)
hashes={}
for key,item in sources.items():
    f=Path(f'acres-{key}.zip')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==item['sha256']
    with zipfile.ZipFile(f) as z:
        assert z.namelist()==['matches.csv']
        data=list(csv.DictReader(io.StringIO(z.read('matches.csv').decode())))
    head,name,number=key.split('-')
    rival='g5' if head=='g5' else name
    assert len(data)==(200 if head=='g5' else 2000)
    for h in data:
        arm=h['arm']
        i=int(h['block'])
        deal=int(h['deal'])
        side=int(h['side'])
        assert arm in arms and (arm==name if head=='g5' else head=='acpc')
        assert i==int(number) if head=='g5' else i//5==int(number)
        assert 0<=i<sizes[rival] and side in (0,1)
        assert (deal-starts[rival])//100==i and int(h['seat'])==(deal+side)%2
        if deal not in hashes:hashes[deal]=hashlib.sha256(bytes(np.random.default_rng(deal).permutation(52).astype(np.uint8))).hexdigest()
        assert h['digest']==hashes[deal]
        k=(rival,i,arm)
        assert (deal,side) not in by[k]
        by[k][deal,side]=h
assert len(set(hashes.values()))==len(hashes)==12500
blocks=[]
out={}
for rival,total in sizes.items():
    data={}
    block_rates={}
    for arm in arms:
        allrows=[]
        rates=[]
        for i in range(total):
            d=by[rival,i,arm]
            assert len(d)==200
            rows=[d[k] for k in sorted(d)]
            allrows.extend(rows)
            m=summarize(rows)
            assert m['btn']==100
            rates.append(m['bb100'])
            blocks.append(dict(rival=rival,arm=arm,block=i,**m))
        block_rates[arm]=rates
        p=summarize(allrows)
        p['interval']=interval(rates)
        assert math.isclose(p['bb100'],p['interval']['mean'],abs_tol=1e-9)
        p['position']={label:summarize([h for h in allrows if int(h['seat'])==i])['bb100'] for i,label in enumerate(['BB','BTN'])}
        data[arm]=p
    data['change']=interval([b-a for a,b in zip(block_rates['robust'],block_rates['acpc'])])
    out[rival]=data
with open('blocks.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(blocks[0]))
    w.writeheader()
    w.writerows(blocks)
Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))

# Compact public paired results outlive expiring run artifacts. Reconstruct decks with
# the seed and NumPy 2.4.6 as in the assertion above. Net columns in big blinds.
for rival,total in sizes.items():
    with open(f'paired-{rival}.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        fields=('bb','pre','decisions','translated')
        w.writerow(['deal','seat']+[a+'_'+k for a in arms for k in fields])
        for i in range(total):
            for key in sorted(by[rival,i,'robust']):
                x,y=[by[rival,i,a][key] for a in arms]
                assert x['seat']==y['seat'] and x['deal']==y['deal']
                w.writerow([key[0],x['seat']]+[r[k] for r in (x,y) for k in fields])
