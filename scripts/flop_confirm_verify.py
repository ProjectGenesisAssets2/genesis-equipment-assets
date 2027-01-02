"""Separate follow-up G5 trial. Verify the archived first comparison too."""
from flop_accounting import *
import base64,gzip
folder=Path('research/dolly-flop')
def unpack(stem):
    record=json.loads((folder/(stem+'.csv.gz.json')).read_text())
    data=gzip.decompress(base64.b64decode(record['data'],validate=True))
    assert record['sha256']==hashlib.sha256(data).hexdigest()
    rows=list(csv.DictReader(io.StringIO(data.decode())))
    assert len(rows)==10000
    for r in rows:
        validate_line(r)
        assert r['digest']==fp(int(r['deal']))
    return rows

old=unpack('g5')
prior=json.loads((folder/'g5.json').read_text())
for a in ('calibrated','flop'):
    values=[r for r in old if r['arm']==a]
    for k,v in metrics(values).items():assert prior[a][k]==v
if '--archive' in sys.argv:
    root.mkdir(exist_ok=True)
    complete=unpack('confirmation')
    for i in range(20):
        (root/f'confirm-{i}.csv').write_bytes(encode([r for r in complete if int(r['block'])==i]))
arms=('calibrated','restricted')
table=[]
decks=set()
for opp,start,m,size in [('g5',15600000000,20,125)]:
    pairs={}
    values={k:[] for k in arms}
    for i in range(m if opp=='g5' else 10):
        paths=[root/f'confirm-{i}.csv']
        for path in paths:
            with path.open() as f:
                for r in csv.DictReader(f):
                    a,b,s,p,d=r['arm'],int(r['block']),int(r['side']),int(r['seat']),int(r['deal'])
                    j=d-start-b*size
                    key=(a,b,s,j)
                    assert key not in pairs and a in arms and s in (0,1) and 0<=j<size
                    assert p==(j+s)%2 and 0<=b<m and (b if opp=='g5' else b//5)==i
                    assert path.name==f'confirm-{i}.csv'
                    assert r['digest']==fp(d) and r['decisions']==r['supervised']
                    if a=='restricted' and s==0:
                        assert r['digest'] not in decks
                        decks.add(r['digest'])
                    validate_line(r)
                    assert r['change'] in ('0','1')
                    if a=='restricted' and response(r):
                        expected={'f':'0','c':'1','r':'2'}[response(r)[0]]
                        if response(r)=='r20000':expected='3'
                        assert r['choice']==expected and int(r['change'])==int(r['before']!=r['choice'])
                        if int(r['change']):assert r['before']=='0' and response(r) in ('f','c','r2800')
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
        block['delta']=round(block['restricted']-block['calibrated'],6)
        block['on_changed_hands']=direct/(2*size)
        table.append(block)
    delta=[y-x for x,y in zip(values[arms[0]],values[arms[1]])]
    results=dict(delta=ci(delta),positive=sum(v>0 for v in delta),zero=delta.count(0),blocks=m,
        changes=dict(changes),prior_blocks=sorted(problem),
        sensitivity=ci([x for i,x in enumerate(delta) if i not in problem]) if m-len(problem)>1 else None)
    for a in arms:
        rows=[r for key,r in pairs.items() if key[0]==a]
        results[a]=dict(**metrics(rows),rate=ci(values[a]))
        if a=='restricted':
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
    assert len(decks)==2500
    half=t.ppf(.9875,m-1)*statistics.stdev(delta)/m**.5
    results['ci97_5']=[round(float(statistics.mean(delta)+sign*half),5) for sign in [-1,1]]
    save('confirmation',results)
    new=[pairs[k] for k in sorted(pairs)]
emit('blocks.csv',encode(table))
print('BLOCKCSV='+encode(table).decode().replace('\n','|'))


def stages(rows):
    calls=[r for r in rows if r['seat']=='1' and r['pre']=='r200r600c']
    branches=defaultdict(list)
    for r in calls:
        lead=re.findall('r[0-9]+|c|f',r['line'].split('/')[1])[0]
        branches[lead].append(r)
    return dict(calls=score(calls),first_flop={k:score(v) for k,v in branches.items()},
        other=score([r for r in rows if not (r['seat']=='1' and r['pre']=='r200r600c')]))
def detail(data,arm):
    groups={k:[r for r in data if r['arm']==k] for k in ('calibrated',arm)}
    a,b=groups.values()
    assert all((x['deal'],x['seat'],x['digest'])==(y['deal'],y['seat'],y['digest']) for x,y in zip(a,b,strict=True))
    d=dict(pre_changed=sum(x['pre']!=y['pre'] for x,y in zip(a,b)),
           by_arm={k:stages(v) for k,v in groups.items()})
    swings=[]
    for j in range(20):
        relevant=lambda r:r['seat']=='1' and r['pre']=='r200r600c' and int(r['block'])==j
        swings.append(sum(int(bool(response(y)))-int(bool(response(x))) for x,y in zip(a,b)
                          if relevant(x) and relevant(y)))
    d['matched_flop_bet_count_delta']=sum(swings)
    d['matched_flop_bet_delta_per100']=ci([x*.4 for x in swings])
    return d
save('breakdown',dict(first=detail(old,'flop'),second=detail(new,'restricted')))
print('VERIFIED')
