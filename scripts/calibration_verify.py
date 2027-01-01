"""Reproduce independently from committed CSV. Optional audit of the original GitHub archives."""
import csv,sys,os,json,math,statistics,zipfile,io,hashlib,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from scipy.stats import t

root=Path('research/dolly-calibration')
scores=json.loads((root/'summary.json').read_text())
extra=json.loads((root/'comparison.json').read_text())
inputs=json.loads((root/'fit.json').read_text())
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
with (root/'calibration.csv').open() as f:session=list(csv.DictReader(f))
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
assert len(blocks)==260
for opp,m in scores['results'].items():
    with (root/f'paired-{opp}.csv').open() as f:rows=list(csv.DictReader(f))
    ids={(int(r['deal']),int(r['seat'])) for r in rows}
    own=Counter(d for d,s in ids)
    ext=opp in ('holdem','final')
    assert len(ids)==len(rows)==(30000 if opp=='holdem' else 10000 if ext else 5000)
    assert len(own)==(15000 if opp=='holdem' else 5000) and all(v==(2 if ext else 1) for v in own.values())
    assert deals.isdisjoint(own)
    deals.update(own)
    series=[r for r in blocks if r['opponent']==opp]
    assert len(series)==(150 if opp=='holdem' else 50 if ext else 20)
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
assert len(deals)==35000
for a,groups in means.items():
    assert len(groups)==5
    avg=statistics.mean(x for x,v,n in groups)
    s=sum(v for x,v,n in groups)
    df=s*s/sum(v*v/(n-1) for x,v,n in groups)
    margin=math.sqrt(s)/5*t.isf(.05/8,df)
    for x,y in zip((avg,avg-margin,avg+margin),extra['weighted']['calibrated-'+a]):near(x,y)
print('Verified five environments, 260 blocks, 275000 hands, 35000 distinct test seeds')
if '--archives' not in sys.argv:sys.exit(0)

def fetch(path):
    return subprocess.check_output(['gh','api',f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/{path}"],timeout=60)

def archive(art):
    buf=fetch(f"artifacts/{art['id']}/zip")
    assert 'sha256:'+hashlib.sha256(buf).hexdigest()==art['digest']
    with zipfile.ZipFile(io.BytesIO(buf)) as z:
        if art['name']=='calibration-results':
            for name in z.namelist():
                if name.endswith('/'):continue
                b=z.read(name)
                if name.startswith('observations/'):
                    assert hashlib.sha256(b).hexdigest()==scores['files'][Path(name).name]
                else:assert b==(root/name).read_bytes()
        elif art['name']=='calibration-fit':
            for name in ['calibration.csv','fit.json']:assert z.read(name)==(root/name).read_bytes()
            assert len(set(z.read('training-decks.txt').splitlines()))==12000
        else:
            name,=z.namelist()
            table=scores['files']
            assert hashlib.sha256(z.read(name)).hexdigest()==table[name]
            if name.startswith('matches-'):
                seq=defaultdict(list)
                for r in csv.DictReader(io.StringIO(z.read(name).decode())):
                    if r['arm']!='calibrated':continue
                    history=seq[(r['block'],r['side'])]
                    assert len(history[-48:])==int(r['trials']) and sum(history[-48:])==int(r['raises'])
                    if r['seat']=='0':history.append(int(r['pre'].startswith('r')))
all_art=[]
for src in sources:
    run=json.loads(fetch(f"runs/{src['id']}"))
    assert run['head_sha']==src['commit'] and run['head_branch']==src['branch']
    assert run['conclusion']=='success'
    all_art.extend(src['artifacts'])
assert len(all_art)==len(set(a['id'] for a in all_art))==41
with ThreadPoolExecutor(max_workers=3) as threads:list(threads.map(archive,all_art))
print('Verified 41 archive checksums, run commits, labels, weights, observations and scorecards')
