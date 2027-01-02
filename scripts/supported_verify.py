"""Independent replay of public actions and pressure estimates on the recorded deals."""
from flop_accounting import *
from pressure_features import observation,features
from pressure_policy import estimate,quote
from acpc_features import cards
import gzip,base64
from supported_policy import support,reactions
folder=Path('research/dolly-supported')
archived='--archive' in sys.argv
arms=('calibrated','pressure')
if archived:
    root.mkdir(exist_ok=True)
    for group in range(1):
        record=json.loads((folder/f'g5-{group}.csv.gz.json').read_text())
        data=gzip.decompress(base64.b64decode(record['data'],validate=True))
        assert record['sha256']==hashlib.sha256(data).hexdigest()
        rows=list(csv.DictReader(io.StringIO(data.decode())))
        assert len(rows)==10000
        for j in range(group*20,group*20+20):
            (root/f'pressure-{j}.csv').write_bytes(encode([r for r in rows if int(r['block'])==j]))

def audit(r,hist,raises):
    p=int(r['seat'])
    edits=json.loads(r['trace'])
    assert len(edits)==int(r['change'])<=2
    if r['arm']=='calibrated':assert not edits
    traces={a[0]:a for a in edits}
    assert len(traces)==len(edits) and len({a[1] for a in edits})==len(edits)
    paid=[100,50];events=[];seen=[]
    for st,line in zip([0,3,4,5],r['line'].split('/')):
        moves=re.findall('r[0-9]+|c|f',line)
        for i,m in enumerate(moves):
            actor=(int(st==0)+i)%2
            prev=max(paid)
            if len(events) in traces:
                _,street,kind,before,target,cost,prob,ref,edge=traces[len(events)]
                assert st==street and st>=4 and p==actor and i<2
                assert cost==paid[p] and target==2*prev<20000 and m=='r'+str(target)
                need=prev-cost
                if need:assert quote(support(raises),0.,target-cost,sum(paid))>0
                assert kind==('face' if need else 'check' if i else 'lead')
                assert before==int(not need)
                deck=np.random.default_rng(int(r['deal'])).permutation(52).tolist()
                e=cards(tuple(sorted(deck[2*p:2*p+2])),tuple(sorted(deck[4:4+st])))[5]
                a,b=estimate(features(hist,st,kind,sum(paid)/100,need/100,e,p),kind)
                z=quote(a,b,target-cost,sum(paid))
                assert z>0 and all(abs(q-t)<.000001 for q,t in [(a,prob),(b,ref),(z,edge)])
                reply=moves[i+1][0]
                seen.append((str(st)+'_'+kind,reply,prob,(cents(r)+cost)/100,target-cost,sum(paid)))
            code={'c':1,'r':2,'f':0}[m[0]]
            events.append((actor,st,code))
            if code==1:paid[actor]=prev
            if code==2:paid[actor]=int(m[1:])
    assert len(seen)==len(edits)
    raises.append(reactions(p,events))
    if len(raises)>48:raises.pop(0)
    hist.append(observation(p,events))
    if len(hist)>48:hist.pop(0)
    return seen

def stat(rr):
    return dict(**score(rr),withheld=sum(int(x['withheld']) for x in rr),actions=sum(int(x['decisions']) for x in rr),
                edits=sum(int(x['change']) for x in rr),edited_hands=sum(int(x['change'])>0 for x in rr),
                translations=sum(int(x['translated']) for x in rr))

def breakdown(rr):
    replies=Counter(r[1] for r in rr)
    return dict(n=len(rr),f=replies['f'],c=replies['c'],r=replies['r'],
                predicted=round(statistics.mean(r[2] for r in rr),4),
                actual=round(replies['f']/len(rr),4),
                incremental_bb=round(sum(r[3] for r in rr),4),
                immediate_bb=sum(r[5] if r[1]=='f' else -r[4] for r in rr)/100)

table=[]
decks=set()
for opp,start,m,size in [('g5',17600000000,20,125),('holdem',17200000000,50,100),('final',17300000000,50,100)]:
    if archived and opp!='g5':continue
    pairs={}
    for i in range(m if opp=='g5' else 10):
        path=root/(f'pressure-{i}.csv' if opp=='g5' else f'matches-{opp}-{i}.csv')
        with path.open() as f:
            for r in csv.DictReader(f):
                a,b,s,d=r['arm'],int(r['block']),int(r['side']),int(r['deal'])
                j=d-start-b*size
                key=a,b,s,j
                assert key not in pairs and a in arms and s in (0,1) and 0<=j<size
                assert int(r['seat'])==(j+s)%2 and 0<=b<m and (b if opp=='g5' else b//5)==i
                assert r['digest']==fp(d) and r['decisions']==r['supervised']
                if a=='pressure' and s==0:
                    assert r['digest'] not in decks
                    decks.add(r['digest'])
                validate_line(r)
                pairs[key]=r
    assert len(pairs)==4*m*size
    pooled=defaultdict(list);first=defaultdict(list)
    problem=[];flags=Counter();rates={a:[] for a in arms}
    for b in range(m):
        z=dict(opponent=opp,block=b)
        for arm in arms:
            net=0
            for side in (0,1):
                hist=[];opens=[];raises=[]
                for j in range(size):
                    r=pairs[arm,b,side,j]
                    net+=cents(r)
                    if opp=='g5':
                        assert int(r['trials'])==len(opens[-48:]) and int(r['raises'])==sum(opens[-48:])
                        if r['seat']=='0':opens.append(int(r['pre'].startswith('r')))
                    trials=audit(r,hist,raises)
                    for k,row in enumerate(trials):
                        pooled[row[0]].append(row)
                        pooled['all'].append(row)
                        pooled['early' if j<size//2 else 'late'].append(row)
                        if k==0:first[row[0]].append(row)
            z[arm]=net/(2*size)
            rates[arm].append(z[arm])
        changed=other=0
        for side in (0,1):
            started=False
            for j in range(size):
                x,y=[pairs[a,b,side,j] for a in arms]
                delta=cents(y)-cents(x)
                if int(y['change']):
                    flags['sessions']+=int(not started)
                    started=True
                    changed+=delta
                else:other+=delta
                if x['line']!=y['line']:
                    flags['distinct']+=1
                    if not started:
                        flags['prior']+=1
                        problem.append(b)
                else:assert delta==0
        z['delta']=(changed+other)/(2*size)
        assert abs(z['pressure']-z['calibrated']-z['delta'])<1e-6
        z['changed']=changed/(2*size)
        z['others']=other/(2*size)
        table.append(z)
    sub=table[-m:]
    d=[z['delta'] for z in sub]
    clean=[x for b,x in enumerate(d) if b not in problem]
    report=dict(delta=ci(d),positive=sum(v>0 for v in d),ties=d.count(0),blocks=m,divergences=dict(flags),
                prior_blocks=sorted(set(problem)),sensitivity=ci(clean) if len(clean)>1 else None,
                changed=ci([z['changed'] for z in sub]),others=ci([z['others'] for z in sub]),
                response={k:breakdown(v) for k,v in pooled.items()},first={k:breakdown(v) for k,v in first.items()})
    for arm in arms:
        rows=[r for k,r in pairs.items() if k[0]==arm]
        report[arm]=dict(**stat(rows),rate=ci(rates[arm]),
                         btn_net=score([r for r in rows if r['seat']=='1'])['net'])
    if opp=='g5':
        report['cohorts']=[ci(d)]
        for g in range(1):
            raw=encode([pairs[k] for k in sorted(pairs) if k[1]//20==g])
            record=dict(sha256=hashlib.sha256(raw).hexdigest(),data=base64.b64encode(gzip.compress(raw,mtime=0)).decode())
            emit(f'g5-{g}.csv',raw)
            if not archived:
                print('SHA'+str(g)+'='+record['sha256'])
                for i in range(0,len(record['data']),6000):print('ARCH'+str(g)+'='+record['data'][i:i+6000])
        if archived:
            assert report==json.loads((folder/'g5.json').read_text())
            assert encode(sub)==(folder/'blocks.csv').read_bytes().split(b'holdem,')[0]
    save(opp,report)
emit('blocks.csv',encode(table))
print('BLOCKCSV='+encode(table).decode().replace('\n','|'))
if archived:
    print('VERIFIED FROM ARCHIVE')
    sys.exit()
checks=[json.loads((root/f'check-{n}.json').read_text()) for n in range(2,11)]
for i,x in enumerate(checks):
    assert x['seats']==i+2 and x['stable']==x['changing']==64
    assert x['equivalent']+x['active']==128
    if i:assert x['equivalent']==128

save('checks',checks)
# 18 strata. Average over equal-length blocks, respecting fixed stratum weights.
bots=('calibrated','pressure')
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
            i=seed-17800000000-10000*shard-250*b-62
            key=b,i,arm
            assert 0<=i<125 and 0<=b<8 and r['kind']==kind and int(r['n'])==n
            assert arm in bots and key not in data
            assert int(r['seat'])==i%n
            assert np.isfinite(float(r['bb'])) and float(r['bb'])>=-float(r['depth'])
            data[key]=r
    assert len(data)==2000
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
        d=rates['pressure']-rates[a]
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
save('synthetic',{a:dict(rate=stratified(np.array(agg[a])),delta=stratified(np.array(agg['pressure'])-agg[a]),
    changes=sum(r['edits'] for r in summary if r['arm']==a)) for a in bots})
emit('synthetic.csv',encode(summary))
print('SYNCSV='+encode(summary).decode().replace('\n','|'))
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.iterdir())}
save('inputs',manifest)
assert len(decks)==30500
print('VERIFIED')
