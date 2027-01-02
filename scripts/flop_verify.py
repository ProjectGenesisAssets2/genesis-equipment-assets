"""Reconcile all tournament logs with the frozen protocol. Input is raw/*.csv and raw/check-*.json."""
import csv, io, json, sys, re, hashlib, statistics, random, zipfile
from decimal import Decimal
from collections import defaultdict,Counter
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.stats import t


root=Path('raw')
out=Path('report')
out.mkdir(exist_ok=True)
def emit(name,raw):
    (out/name).write_bytes(raw)
def save(name,data):
    txt=json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False)
    emit(name+'.json',(txt+'\n').encode())
    print(name+'='+txt)
def encode(rows):
    buf=io.StringIO()
    wr=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    wr.writeheader()
    wr.writerows(rows)
    return buf.getvalue().encode()

@lru_cache(None)
def fp(seed):
    return hashlib.sha256(bytes(np.random.default_rng(seed).permutation(52).astype(np.uint8))).hexdigest()

def cents(r):
    net=Decimal(r['bb'])*100
    assert net==int(net) and abs(net)<=20000
    return int(net)

def score(rows):
    values=[cents(r) for r in rows]
    return dict(n=len(rows),net=sum(values)/100,won=sum(max(v,0) for v in values)/100,
        lost=-sum(min(v,0) for v in values)/100,loss30=sum(v<=-3000 for v in values),
        stacks=sum(v==-20000 for v in values))

def ci(v):
    m=statistics.mean(v)
    d=statistics.stdev(v)*t.ppf(.975,len(v)-1)/len(v)**.5
    return [round(float(x),5) for x in (m,m-d,m+d)]

def validate_line(r):
    # ACPC r means total commitment across all streets. Reconcile fold payoffs
    # and showdown magnitude independently, including uncalled increments.
    paid=[100,50]
    decisions=0
    seat=int(r['seat'])
    folded=None
    streets=r['line'].split('/')
    assert streets[0]==r['pre'] and len(streets)<=4
    for j,street in enumerate(streets):
        tokens=re.findall('r[0-9]+|c|f',street)
        assert ''.join(tokens)==street
        for i,token in enumerate(tokens):
            assert folded is None
            p=(int(j==0)+i)%2
            decisions+=int(p==seat)
            if token=='f':
                assert paid[p]<max(paid)
                folded=p
            elif token=='c':paid[p]=max(paid)
            else:
                size=int(token[1:])
                assert max(paid)<size<=20000
                paid[p]=size
    assert decisions==int(r['decisions'])
    if folded is None:
        assert paid[0]==paid[1] and abs(cents(r)) in (0,paid[0])
    else:assert cents(r)==paid[folded]*(-1 if folded==seat else 1)


def response(r):
    if r['seat']!='1' or r['pre']!='r200r600c':return ''
    t=re.findall('r[0-9]+|c|f',r['line'].split('/')[1])
    if t[0]!='r1400':return ''
    return t[1]

def metrics(rows):
    spot=[r for r in rows if response(r)]
    changes=[r for r in rows if int(r['change'])]
    return dict(**score(rows),trials=len(spot),actions=dict(Counter(response(r)[0] for r in spot)),
        node_net=score(spot)['net'],decisions=sum(int(r['decisions']) for r in rows),
        translated=sum(int(r['translated']) for r in rows),
        interventions=len(changes),btn=score([r for r in rows if r['seat']=='1'])['net'],
        threebets=sum(r['seat']=='1' and r['pre'].startswith('r200r600') for r in rows))

def by_response(rows):
    pool=defaultdict(list)
    for r in rows:
        if not int(r['change']):continue
        tokens=re.findall('r[0-9]+|c|f',r['line'].split('/')[1])
        assert tokens[1] in ['r2800','c','f']
        label=('raise_'+tokens[2][0]) if tokens[1]=='r2800' else tokens[1]
        pool[label].append(r)
    return {k:dict(**score(rr),above_fold=sum(cents(r)+600 for r in rr)/100) for k,rr in pool.items()}

checks=[json.loads((root/f'check-{n}.json').read_text()) for n in range(2,11)]
for i,x in enumerate(checks):
    assert x['seats']==i+2 and x['stable']==x['changing']==64
    assert x['equivalent']+x['active']==128
    if i:assert x['equivalent']==128

save('checks',checks)
arms=('calibrated','flop')
table=[]
decks=set()
for opp,start,m,size in [('g5',14600000000,20,125),('holdem',14200000000,50,100),('final',14300000000,50,100)]:
    pairs={}
    values={k:[] for k in arms}
    for i in range(m if opp=='g5' else 10):
        paths=[root/f'g5-{a}-{i}.csv' for a in arms] if opp=='g5' else [root/f'matches-{opp}-{i}.csv']
        for path in paths:
            with path.open() as f:
                for r in csv.DictReader(f):
                    a,b,s,p,d=r['arm'],int(r['block']),int(r['side']),int(r['seat']),int(r['deal'])
                    j=d-start-b*size
                    key=(a,b,s,j)
                    assert key not in pairs and a in arms and s in (0,1) and 0<=j<size
                    assert p==(j+s)%2 and 0<=b<m and (b if opp=='g5' else b//5)==i
                    if opp=='g5':assert path.name==f'g5-{a}-{i}.csv'
                    assert r['digest']==fp(d) and r['decisions']==r['supervised']
                    if a=='flop' and s==0:
                        assert r['digest'] not in decks
                        decks.add(r['digest'])
                    validate_line(r)
                    assert r['change'] in ('0','1')
                    if a=='flop' and response(r):
                        expected={'f':'0','c':'1','r':'2'}[response(r)[0]]
                        if response(r)=='r20000':expected='3'
                        assert r['choice']==expected and int(r['change'])==int(r['before']!=r['choice'])
                        if int(r['change']):assert r['before'] in ('0','1') and response(r) in ('f','c','r2800')
                    else:assert r['change']=='0' and not r['choice'] and not r['before']
                    pairs[key]=r
    assert len(pairs)==4*m*size
    problem=set()
    changes=Counter()
    for b in range(m):
        block=dict(opponent=opp,block=b)
        for a in arms:
            net=0
            for side in (0,1):
                history=[]
                for j in range(size):
                    r=pairs[a,b,side,j]
                    net+=cents(r)
                    if opp=='g5':
                        assert int(r['trials'])==len(history[-48:]) and int(r['raises'])==sum(history[-48:])
                        if r['seat']=='0':history.append(int(r['pre'].startswith('r')))
            block[a]=net/(2*size)
            values[a].append(block[a])
        direct=0
        for side in (0,1):
            exposed=False
            for j in range(size):
                x,y=[pairs[a,b,side,j] for a in arms]
                if int(y['change']):
                    changes['sessions']+=int(not exposed)
                    exposed=True
                    direct+=cents(y)-cents(x)
                    changes[y['before']+'->'+y['choice']]+=1
                if x['line']!=y['line']:
                    changes['divergent']+=1
                    if not exposed:
                        problem.add(b)
                        changes['prior']+=1
                else:assert cents(x)==cents(y)
        block['delta']=round(block['flop']-block['calibrated'],6)
        block['on_changed_hands']=direct/(2*size)
        table.append(block)
    delta=[y-x for x,y in zip(values[arms[0]],values[arms[1]])]
    results=dict(delta=ci(delta),positive=sum(v>0 for v in delta),zero=delta.count(0),blocks=m,
        changes=dict(changes),prior_blocks=sorted(problem),
        sensitivity=ci([x for i,x in enumerate(delta) if i not in problem]) if m-len(problem)>1 else None)
    for a in arms:
        rows=[r for key,r in pairs.items() if key[0]==a]
        results[a]=dict(**metrics(rows),rate=ci(values[a]))
        if a=='flop':
            if opp=='g5':
                # Local effect vs a known fold. No inference about the missing
                # call continuation when the original proposal was a call.
                reclassified=[r for r in rows if r['before']=='0' and r['change']=='1']
                results['replaced_folds']=dict(**score(reclassified),
                    recovered_bb=sum(cents(r)+600 for r in reclassified)/100,
                    contribution=ci([sum(cents(r)+600 for r in reclassified if int(r['block'])==j)/(2*size)
                                     for j in range(m)]))
                results['by_proposal']={k:by_response([r for r in rows if r['before']==k]) for k in ['0','1']}
                results['outside_changed_hands']=ci([z['delta']-z['on_changed_hands'] for z in table if z['opponent']==opp])
                clean=[]
                for b in range(m):
                    for side in (0,1):
                        for j in range(size):
                            x,y=[pairs[arm,b,side,j] for arm in arms]
                            if y['change']=='1':
                                if response(x) and response(x)[0]==['f','c'][int(y['before'])]:
                                    clean.append((x,y))
                                break
                            if x['line']!=y['line']:break
                results['first_clean']={'n':len(clean),'delta_bb':sum(cents(y)-cents(x) for x,y in clean)/100}
            results['replies']=by_response(rows)
            results['changed_hands_delta_bb']=round(sum(z['on_changed_hands'] for z in table if z['opponent']==opp)*2*size/100,2)
    if opp=='g5':
        import base64,gzip
        evidence=encode([pairs[k] for k in sorted(pairs)])
        emit('g5.csv',evidence)
        archive=base64.b64encode(gzip.compress(evidence,mtime=0)).decode()
        for j in range(0,len(archive),6000):print('G5DATA='+archive[j:j+6000])
        results['csv_sha256']=hashlib.sha256(evidence).hexdigest()
    save(opp,results)
emit('blocks.csv',encode(table))
print('BLOCKCSV='+encode(table).decode().replace('\n','|'))

# 18 strata. Average over equal-length blocks, respecting fixed stratum weights.
bots=('076','final','context','calibrated','flop')
summary=[]
agg=defaultdict(list)
for shard in range(18):
    n=2+shard%9
    kind=['stable','changing'][shard//9]
    data={}
    with (root/f'synthetic-{shard}.csv').open() as f:
        for r in csv.DictReader(f):
            b=int(r['block'])
            seed=int(r['seed'])
            arm=r['arm']
            i=seed-14800000000-10000*shard-250*b-62
            key=b,i,arm
            assert 0<=i<125 and 0<=b<8 and r['kind']==kind and int(r['n'])==n
            assert arm in bots and key not in data
            assert int(r['seat'])==i%n
            assert np.isfinite(float(r['bb'])) and float(r['bb'])>=-float(r['depth'])
            data[key]=r
    assert len(data)==5000
    for b in range(8):
        for i in range(125):
            rr=[data[b,i,k] for k in bots]
            seed=int(rr[0]['seed'])
            deck=list(range(52))
            random.Random(f'ev1/{n}/{seed}').shuffle(deck)
            digest=hashlib.sha256(bytes(deck)).hexdigest()
            assert digest not in decks and all(r['deck']==digest for r in rr)
            decks.add(digest)
            assert len({(r['pattern'],r['depth']) for r in rr})==1
            if n>2:assert rr[-1]['bb']==rr[-2]['bb'] and rr[-1]['edit']=='0'
    rates={a:np.array([sum(float(data[b,i,a]['bb']) for i in range(125))*.8 for b in range(8)]) for a in bots}
    for a in bots:
        d=rates['flop']-rates[a]
        records=[r for k,r in data.items() if k[2]==a]
        rate,lo,hi=ci(rates[a].tolist())
        delta,lower,upper=ci(d.tolist())
        agg[a].append(rates[a])
        summary.append(dict(n=n,regime=kind,arm=a,hands=len(records),rate=rate,lo=lo,hi=hi,
            candidate_minus_arm=delta,lower=lower,upper=upper,edits=sum(int(r['edit']) for r in records)))
def stratified(v):
    terms=v.var(axis=1,ddof=1)/v.shape[1]/len(v)**2
    se=np.sqrt(terms.sum())
    df=terms.sum()**2/np.sum(terms**2/(v.shape[1]-1)) if se else 1
    half=t.ppf(.975,df)*se
    return [round(float(x),5) for x in (v.mean(),v.mean()-half,v.mean()+half)]
save('synthetic',{a:dict(rate=stratified(np.array(agg[a])),delta=stratified(np.array(agg['flop'])-agg[a]),
    changes=sum(r['edits'] for r in summary if r['arm']==a)) for a in bots})
emit('synthetic.csv',encode(summary))
print('SYNCSV='+encode(summary).decode().replace('\n','|'))
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.iterdir())}
save('inputs',manifest)
assert len(decks)==30500
print('VERIFIED')
