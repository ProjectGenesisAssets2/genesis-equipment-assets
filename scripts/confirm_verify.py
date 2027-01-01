"""Reproduce independently from committed CSV. Optional audit of the original GitHub archives."""
import csv,sys,os,json,math,statistics,zipfile,io,hashlib,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from scipy.stats import t

root=Path('research/dolly-confirm')
import numpy as np
from decimal import Decimal
from functools import lru_cache
frozen=Path('research/dolly-calibration')
sources=json.loads((root/'sources.json').read_text())
remote='--archives' in sys.argv

def publish(name,buf):
    if remote:(root/name).write_bytes(buf)
    else:assert (root/name).read_bytes()==buf

def fetch(path):
    return subprocess.check_output(['gh','api',f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/{path}"],timeout=80)

def get(art):
    buf=fetch(f"artifacts/{art['id']}/zip")
    assert 'sha256:'+hashlib.sha256(buf).hexdigest()==art['digest']
    return art['name'],buf

@lru_cache(None)
def fingerprint(seed):
    return hashlib.sha256(bytes(np.random.default_rng(seed).permutation(52).astype(np.uint8))).hexdigest()

if remote:
    all_art=[]
    for src in sources:
        run=json.loads(fetch(f"runs/{src['id']}"))
        assert run['head_sha']==src['commit'] and run['head_branch']==src['branch']
        if src['id']==53199402950:
            assert run['conclusion']=='failure'
            jobs=json.loads(fetch(f"runs/{src['id']}/jobs?per_page=100"))['jobs']
            assert [j['id'] for j in jobs if j['conclusion']=='failure']==[164742807327]
            assert [j['name'] for j in jobs if j['conclusion']=='skipped']==['report']
            assert sum(j['conclusion']=='success' for j in jobs)==38
        else:assert run['conclusion']=='success'
        all_art.extend(src['artifacts'])
    assert len(all_art)==len(set(a['id'] for a in all_art))==66
    with ThreadPoolExecutor(max_workers=3) as threads:archives=dict(threads.map(get,all_art))
    assert len(archives)==66
    print('Checked all 66 original archive digests')
    with zipfile.ZipFile(io.BytesIO(archives.pop('calibration-fit'))) as z:
        for f in ['fit.json','calibration.csv']:assert z.read(f)==(frozen/f).read_bytes()
        training=set(z.read('training-decks.txt').decode().splitlines())
        assert len(training)==12000
    with zipfile.ZipFile(io.BytesIO(archives.pop('confirm-results'))) as z:
        for name in ('summary.json','comparison.json','blocks.csv'):
            publish(name,z.read(name))
        for opp in ('holdem','final','stable','changing','unseen'):
            data=z.read(f'paired-{opp}.csv')
            if opp=='holdem':
                lines=data.splitlines(keepends=True)
                assert len(lines)==60001
                for i in range(12):
                    publish(f'holdem-{i:02}.csv',lines[0]+b''.join(lines[1+i*5000:1+(i+1)*5000]))
            else:publish(f'paired-{opp}.csv',data)
        files=json.loads(z.read('summary.json'))['files']
        assert len(files)==39
        for name,sha in files.items():
            original=('check-'+str(int(name[6:-5])-2) if name.startswith('check-') else name[:-4].replace('matches-','match-'))
            with zipfile.ZipFile(io.BytesIO(archives.pop(original))) as src:
                data=src.read(name)
                assert data==z.read('observations/'+name) and hashlib.sha256(data).hexdigest()==sha
            if name.startswith('matches-'):
                seq=defaultdict(list)
                for r in csv.DictReader(io.StringIO(data.decode())):
                    if r['arm']!='calibrated':continue
                    history=seq[(r['block'],r['side'])]
                    assert len(history[-48:])==int(r['trials']) and sum(history[-48:])==int(r['raises'])
                    if r['seat']=='0':history.append(int(r['pre'].startswith('r')))
    assert len(archives)==25
    g5out=io.StringIO()
    writer=None
    for i in range(25):
        with zipfile.ZipFile(io.BytesIO(archives.pop(f'confirm-g5-{i}'))) as z:
            records=list(csv.DictReader(io.StringIO(z.read(f'g5-{i}.csv').decode())))
            assert len(records)==400 and all(int(r['block'])==i for r in records)
            if writer is None:
                writer=csv.DictWriter(g5out,fieldnames=list(records[0]),lineterminator='\n')
                writer.writeheader()
            writer.writerows(records)
    publish('g5.csv',g5out.getvalue().encode())
scores=json.loads((root/'summary.json').read_text())
extra=json.loads((root/'comparison.json').read_text())
inputs=json.loads((frozen/'fit.json').read_text())
sources=json.loads((root/'sources.json').read_text())
arms=['acpc','memory','family','blend','calibrated']
# Independent likelihood calculation with sequential beta predictive factors.
def probability(n,r):
    def log_likelihood(g):
        opened,total=inputs['counts'][g]
        return (sum(math.log(opened+.5+k) for k in range(r))
                +sum(math.log(total-opened+.5+k) for k in range(n-r))
                -sum(math.log(total+1+k) for k in range(n)))
    return 1/(1+math.exp(log_likelihood('pool')-log_likelihood('mirror')))
with (frozen/'calibration.csv').open() as f:session=list(csv.DictReader(f))
assert len(session)==120
for g in ('mirror','pool'):
    group=[r for r in session[:80] if (r['environment']=='3')==(g=='mirror')]
    assert inputs['counts'][g]==[sum(int(r[k]) for r in group) for k in ('opened','opportunities')]
    assert all(r['split']=='fit' for r in group)
assert all(r['split']=='validation' for r in session[80:])
def near(x,y):
    assert abs(x-y)<=.0000051,(x,y)
def check_ci(values,want):
    avg=statistics.mean(values)
    margin=t.isf(.025,len(values)-1)*statistics.stdev(values)/math.sqrt(len(values))
    for x,y in zip([avg,avg-margin,avg+margin],want,strict=True):near(x,y)
deals=set()
means=defaultdict(list)
with (root/'blocks.csv').open() as f:blocks=list(csv.DictReader(f))
assert len(blocks)==410
for opp,m in scores['results'].items():
    paths=sorted(root.glob('holdem-*.csv')) if opp=='holdem' else [root/f'paired-{opp}.csv']
    rows=[]
    for p in paths:
        with p.open() as f:rows.extend(csv.DictReader(f))
    ids={(int(r['deal']),int(r['seat'])) for r in rows}
    own=Counter(d for d,s in ids)
    ext=opp in ('holdem','final')
    assert len(ids)==len(rows)==(60000 if opp=='holdem' else 10000 if ext else 5000)
    assert len(own)==(30000 if opp=='holdem' else 5000) and all(v==(2 if ext else 1) for v in own.values())
    assert deals.isdisjoint(own)
    deals.update(own)
    series=[r for r in blocks if r['opponent']==opp]
    assert len(series)==(300 if opp=='holdem' else 50 if ext else 20)
    rates={}
    for arm in arms:
        buckets=defaultdict(list)
        total=[]
        for r in rows:
            value=int(r[arm+'_centibb'])
            assert abs(value)<=20000
            buckets[int(r['block'])].append(value)
            total.append(value)
        assert len(buckets)==len(series)
        rates[arm]=[]
        for r in series:
            b=buckets[int(r['block'])]
            assert len(b)==int(r['hands'])
            rates[arm].append(statistics.mean(b))
            near(rates[arm][-1],float(r[arm]))
        check_ci(rates[arm],m[arm]['rate_ci'])
        assert sum(total)/100==m[arm]['net']
        assert sum(max(0,v) for v in total)/100==m[arm]['gross_won']
        assert -sum(min(0,v) for v in total)/100==m[arm]['gross_lost']
        assert sum(v<=-3000 for v in total)==m[arm]['loss30']
        assert total.count(-20000)==m[arm]['stacks']
        for col,stat in [('edited','edits'),('decisions','decisions')]:
            assert sum(int(r[arm+'_'+col]) for r in rows)==m[arm][stat]
        for seat in (0,1):
            vals=[v for v,r in zip(total,rows) if int(r['seat'])==seat]
            near(statistics.mean(vals),extra['breakdown'][opp][arm][('BB','BTN')[seat]])
    for r in rows:
        n,raises=int(r['trials']),int(r['raises'])
        assert 0<=raises<=n<=48
        near(probability(n,raises),float(r['weight']))
        a,b,k=[int(r[c]) for c in ('initial','revision','chosen')]
        assert k in (-1,a,b) and int(r['calibrated_edited'])==(k!=-1)
    assert Counter(r['source'] for r in rows)==extra['breakdown'][opp]['count']
    for a in arms[:-1]:
        changes=[u-v for u,v in zip(rates['calibrated'],rates[a])]
        check_ci(changes,m['calibrated-'+a])
        means[a].append((statistics.mean(changes),statistics.variance(changes)/len(changes),len(changes)))
assert len(deals)==50000
for a,groups in means.items():
    assert len(groups)==5
    avg=statistics.mean(x for x,v,n in groups)
    s=sum(v for x,v,n in groups)
    df=s*s/sum(v*v/(n-1) for x,v,n in groups)
    margin=math.sqrt(s)/5*t.isf(.05/8,df)
    for x,y in zip((avg,avg-margin,avg+margin),extra['weighted']['calibrated-'+a]):near(x,y)

assert extra['primary']==(scores['results']['holdem']['calibrated-blend'][1]>0)
assert extra['retained']==(scores['results']['final']['calibrated-blend'][1]>-10)
assert extra['superiority']==(extra['primary'] and extra['retained'] and all(q[1]>0 for q in extra['weighted'].values()))
print('Verified panel with 410 blocks and 425000 outcomes')
assert len(scores['regression'])==9 and all(x['active']+x['equivalent']==128 for x in scores['regression'])

def ci(xs):
    m=statistics.mean(xs)
    w=t.isf(.025,len(xs)-1)*statistics.stdev(xs)/math.sqrt(len(xs))
    return [round(float(a),5) for a in (m,m-w,m+w)]

with (root/'g5.csv').open() as f:raw=list(csv.DictReader(f))
assert len(raw)==10000
collect=defaultdict(dict)
histories=defaultdict(list)
seen_g5=set()
for r in raw:
    d,seat,block,side=[int(r[k]) for k in ['deal','seat','block','side']]
    ix=d-12600000000-100*block
    assert 0<=block<25 and 0<=ix<100 and side in (0,1) and seat==(ix+side)%2
    assert r['digest']==fingerprint(d) and d not in deals
    if remote:assert r['digest'] not in training
    seen_g5.add(r['digest'])
    assert int(r['translated']) in (0,1) and r['decisions']==r['supervised']
    arm=r['arm']
    key=(d,side)
    assert arm in ('blend','calibrated') and arm not in collect[key]
    if arm=='calibrated':
        h=histories[block,side]
        assert int(r['trials'])==len(h[-48:]) and int(r['raises'])==sum(h[-48:])
        near(probability(len(h[-48:]),sum(h[-48:])),float(r['weight']))
        if seat==0:h.append(int(r['pre'].startswith('r')))
    net=Decimal(r['bb'])*100
    assert abs(net)<=20000 and int(net)==net
    collect[key][arm]=int(net)
assert len(collect)==5000 and len(seen_g5)==2500
modes=['blend','calibrated']
g5={'blocks':25,'decks':2500}
rates={}
for arm in modes:
    chips=[p[arm] for _,p in sorted(collect.items())]
    rates[arm]=[statistics.mean(chips[i:i+200]) for i in range(0,5000,200)]
    g5[arm]=dict(hands=len(chips),net=sum(chips)/100,rate_ci=ci(rates[arm]),
        gross_won=sum(max(0,v) for v in chips)/100,gross_lost=-sum(min(0,v) for v in chips)/100,
        loss30=sum(x<=-3000 for x in chips),stacks=chips.count(-20000),
        **{name:sum(int(r[key]) for r in raw if r['arm']==arm)
           for key,name in [('decisions','decisions'),('edited','edits'),('translated','translations')]})
g5['delta']=ci([x-y for x,y in zip(rates['calibrated'],rates['blend'])])
g5['external_regression']=g5['delta'][2]<0
g5['confirmed_panel']=extra['primary'] and extra['retained']
g5['global_panel']=extra['superiority']
publish('g5-summary.json',json.dumps(g5,indent=2,sort_keys=True).encode())
out=io.StringIO()
writer=csv.writer(out,lineterminator='\n')
writer.writerow(['block','blend','calibrated','difference'])
for i,(a,b) in enumerate(zip(rates['blend'],rates['calibrated'])):
    writer.writerow([i,a,b,round(b-a,5)])
publish('g5-blocks.csv',out.getvalue().encode())
print('Verified G5 with 25 blocks and 10000 outcomes',g5)
