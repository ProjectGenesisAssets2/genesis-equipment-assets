"""Reconcile the ZIPs with the committed models and replay the deal fingerprints."""
from pathlib import Path
import io, csv, os, subprocess, sys, random, math, statistics
import numpy as np
from scipy.stats import t
from decimal import Decimal
import hashlib,json,zipfile,collections
folder=Path('research/dolly-policy')
split='--family' in sys.argv
reference=folder
if split:folder=folder/'family'
src=json.loads((folder/'sources.json').read_text())
def gh(path):
    return subprocess.check_output(['gh','api',f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/{path}"],timeout=30)
for run in src:
    if '--fetch' in sys.argv:
        actual=json.loads(gh(f"runs/{run['run']}"))
        assert actual['conclusion']=='success' and actual['head_sha']==run['sha'] and actual['head_branch']==run['branch']
    def check_zip(art):
        f=Path('dp-'+art['name']+'.zip')
        if '--fetch' in sys.argv:f.write_bytes(gh(f"artifacts/{art['id']}/zip"))
        assert hashlib.sha256(f.read_bytes()).hexdigest()==art['digest'][7:]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=3) as workers:
        list(workers.map(check_zip,run['artifacts']))
def raw(archive,name):
    with zipfile.ZipFile(archive) as f:return f.read(name)
fit=json.loads(raw('dp-paired-fit.zip','fit.json'))
seen=set()
n=collections.Counter()
for part in range(16):
    name=f'paired-{part}.json'
    data=raw(f'dp-labels-{part}.zip',name)
    assert hashlib.sha256(data).hexdigest()==fit['files'][name]
    batch=json.loads(data)
    assert len(batch)==4000
    for idx,(deal,digest,k,x,base,labels) in enumerate(batch):
        assert deal==8100000000+part*10000+idx and k==idx//250%4
        assert digest not in seen
        seen.add(digest)
        n['family_'+str(k)]+=1
        n['hands']+=1
        if idx%250==0:observed=0
        if x:
            assert len(x)==46 and x[0]==3 and x[42]==min(observed,48)
            n['probes']+=1
            if x[40]==0:assert base==-x[10]
            for slot,(alt,y) in labels.items():
                if slot=='0':assert alt==-x[10]
                else:n['rollouts']+=1
                assert abs(alt)<=200 and abs(y*(2*x[9])-(alt-base))<1e-6
                n['options']+=1
        else:assert not labels
        observed+=int(not (idx%2==0 and not x and base==-.5))
assert all(v==n[k] for k,v in fit['sizes'].items())
print(n)
for name in ['fit.json','memory.json','blind.json']:
    assert raw('dp-paired-fit.zip',name)==(reference/name).read_bytes()
    if split:assert raw('dp-family-fit.zip',name)==(folder/name).read_bytes()
if split:
    refit=json.loads(raw('dp-family-fit.zip','fit.json'))
    assert refit['files']==fit['files'] and refit['sizes']==fit['sizes']
def digest(deal,ext):
    if ext:deck=np.random.default_rng(deal).permutation(52).astype(np.uint8)
    else:
        deck=list(range(52))
        random.Random(f'ev1/2/{deal}').shuffle(deck)
    return hashlib.sha256(bytes(deck)).hexdigest()
for deal in range(16):
    for i,signature,*_ in json.loads(raw(f'dp-labels-{deal}.zip',f'paired-{deal}.json')):
        assert digest(i,False)==signature
print('Training decks regenerated',len(seen))
for name in ('summary.json','blocks.csv'):
    assert raw('dp-policy-results.zip',name)==(folder/name).read_bytes()
res=json.loads((folder/'summary.json').read_text())
assert len(res['files'])==39
paired=collections.defaultdict(dict)
keys=collections.defaultdict(set)
hashes={}
for name,h in res['files'].items():
    b=raw('dp-policy-results.zip','observations/'+name)
    assert hashlib.sha256(b).hexdigest()==h
    if name.endswith('.json'):
        assert b==raw('dp-check-'+str(int(name[6:-5])-2)+'.zip',name)
        continue
    assert b==raw('dp-'+name[:-4].replace('matches-','match-')+'.zip',name)
    ext=name.startswith('matches-')
    for r in csv.DictReader(io.StringIO(b.decode())):
        opp=name.split('-')[1] if ext else r['kind']
        arm=r['arm']
        block,deal,side,seat=[int(r[k]) for k in ['block','deal','side','seat']]
        if deal not in hashes:hashes[deal]=digest(deal,ext)
        assert r['digest']==hashes[deal] and r['digest'] not in seen
        assert seat==(deal+side)%2
        chips=Decimal(r['bb'])*100
        assert int(chips)==chips and abs(chips)<=20000
        key=(opp,block,deal,seat)
        assert arm not in paired[key]
        paired[key][arm]=(int(chips),int(r['decisions']),int(r['edited']),int(r['first']),int(r['action']))
        keys[opp].add(key)
assert len(paired)==35000 and len(set(hashes.values()))==len(hashes)==25000
if split:
    first={}
    for opp in keys:
        with (reference/('paired-'+opp+'.csv')).open() as f:
            for row in csv.DictReader(f):
                deal=int(row['deal'])
                if deal not in first:first[deal]=digest(deal,opp in ('holdem','final'))
    assert len(first)==25000 and set(first).isdisjoint(hashes)
    assert set(first.values()).isdisjoint(hashes.values())
    assert {i+1000000000 for i in first}==set(hashes)
    print('The two test sets share no decks')
arms=['acpc','memory','family','masked'] if split else ['acpc','memory','blind']
pairs=[('family','acpc'),('family','memory'),('family','masked'),('masked','acpc'),('memory','acpc')] if split else [('memory','acpc'),('blind','acpc'),('memory','blind')]
def ci(xs):
    m=statistics.mean(xs)
    half=t.isf(.025,len(xs)-1)*statistics.stdev(xs)/math.sqrt(len(xs))
    return np.array([m,m-half,m+half])
def verify_ci(xs,expected):
    assert np.max(abs(ci(xs)-expected))<.000006
def publish(name,b):
    if '--write' in sys.argv:(folder/name).write_bytes(b)
    else:assert (folder/name).read_bytes()==b
extra={}
for opp,k in sorted(keys.items()):
    m=res['results'][opp]
    rows=[(key,paired[key]) for key in sorted(k)]
    z=io.StringIO()
    writer=csv.writer(z,lineterminator='\n')
    writer.writerow(['block','deal','seat']+[a+'_'+col for a in arms for col in ('chips','decisions','edited','proposal','action')])
    for (_,block,deal,seat),r in rows:
        writer.writerow([block,deal,seat]+[x for a in arms for x in r[a]])
    publish('paired-'+opp+'.csv',z.getvalue().encode())
    rates={}
    extra[opp]={}
    for a in arms:
        data=np.array([r[a] for key,r in rows],dtype=np.int64)
        v=data[:,0]
        cnt=m[a]['blocks']
        assert m[a]['hands']==len(v)
        assert m[a]['net']==v.sum()/100
        assert m[a]['gross_won']==v[v>0].sum()/100 and m[a]['gross_lost']==-v[v<0].sum()/100
        assert m[a]['loss30']==(v<=-3000).sum() and m[a]['stacks']==(v==-20000).sum()
        assert m[a]['decisions']==data[:,1].sum() and m[a]['edits']==data[:,2].sum()
        assert m[a]['probes']==(data[:,3]>=0).sum()
        rates[a]=v.reshape(cnt,-1).mean(axis=1)
        verify_ci(rates[a].tolist(),m[a]['rate_ci'])
        extra[opp][a]={}
        for seat in (0,1):
            x=[r[a][0] for key,r in rows if key[3]==seat]
            extra[opp][a][('BB','BTN')[seat]]=round(statistics.mean(x),4)
    for a,b in pairs:
        verify_ci((rates[a]-rates[b]).tolist(),m[a+'-'+b])
    # Breakdown of the observed net difference. Against Final, subsequent
    # hands may change even when no new action is changed in that hand.
    decomp=collections.defaultdict(list)
    for key,r in rows:
        original=r['acpc']
        v,_,edited,proposal,move=r['family' if split else 'memory']
        code=f'{proposal}->{move}' if edited else 'unchanged'
        decomp[code].append(v-original[0])
    extra[opp]['contribution']={k:[len(v),sum(v)/100] for k,v in decomp.items()}
publish('analysis.json',json.dumps(extra,indent=2,sort_keys=True).encode())
print('Valid',len(paired),'matched hands,',len(hashes),'new distinct decks,',len(src[0]['artifacts'])+len(src[1]['artifacts']),'ZIPs')
