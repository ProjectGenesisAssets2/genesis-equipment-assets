"""Independent evaluator. Run from repo root with Python 3.11+, numpy and scipy.
--archives DIR reads original, unmodified Actions ZIPs named as in sources.json.
Without arguments, verify the committed evidence and reproduce derived results.
"""
import csv, io, json, sys, re, hashlib, statistics, random, zipfile
from decimal import Decimal
from collections import defaultdict,Counter
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.stats import t

root=Path('research/dolly22')
remote=len(sys.argv)>1
if remote:
    assert sys.argv[1]=='--archives'
    src=Path(sys.argv[2])
    for run in json.loads((root/'sources.json').read_text()):
        assert run['conclusion']=='success'
        for art in run['artifacts']:
            raw=(src/(art['name']+'.zip')).read_bytes()
            assert 'sha256:'+hashlib.sha256(raw).hexdigest()==art['digest']
            z=zipfile.ZipFile(io.BytesIO(raw))
            assert len(z.namelist())==1
            name=z.namelist()[0]
            assert re.fullmatch(r'(g5-\d+\.csv|matches-(final|holdem)-\d+\.csv|check-\d+.json)',name)
            (root/name).write_bytes(z.read(name))

def emit(name,data):
    if remote:(root/name).write_bytes(data)
    else:assert (root/name).read_bytes()==data,name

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

def group(rows):
    out=defaultdict(list)
    for r in rows:
        pre=r['pre']
        if r['seat']=='1':
            if pre=='r200r600c':key='BTN-2-6-call'
            elif pre=='r200r600f':key='BTN-2-6-fold'
            elif pre.startswith('r200r600r'):key='BTN-2-6-raise'
            elif pre=='r200c':key='BTN-2-call'
            else:key='BTN-other'
        else:key='BB-limp' if pre.startswith('c') else 'BB-open' if pre.startswith('r') else 'BB-walk'
        out[key].append(r)
    return {k:score(v) for k,v in out.items()}

def streets(rows):
    out=defaultdict(list)
    for r in rows:
        if r['seat']!='1' or r['pre']!='r200r600c':continue
        post=r['line'].split('/')[1:]
        a,b=re.findall('r[0-9]+|c|f',post[0])[:2]
        first=('check' if a=='c' else 'bet')+'-'+('raise' if b.startswith('r') else 'fold' if b=='f' else 'check' if a=='c' else 'call')
        out['flop-'+first].append(r)
        terminal=('flop','turn','river')[len(post)-1] if post[-1].endswith('f') else 'showdown'
        out['end-'+terminal].append(r)
    return {k:score(v) for k,v in out.items()}

def baseline(rows):
    calls=[r for r in rows if r['seat']=='1' and r['pre']=='r200r600c']
    four=[r for r in rows if r['seat']=='1' and r['pre'].startswith('r200r600r1800')]
    return dict(calls=score(calls),call_diff_fold=sum(cents(r)+200 for r in calls)/100,
        call_loss_exactly_six=sum(cents(r)==-600 for r in calls),four=score(four),
        folds=sum(r['pre']=='r200r600r1800f' for r in four))

def funding(rows):
    # Additive, within-hand accounting only. No simulated changes in future behavior.
    # Start from giving up 2 BB at the three-bet. Split subsequent net by response.
    out=defaultdict(list)
    for r in rows:
        if r['seat']!='1' or not r['pre'].startswith('r200r600'):continue
        rem=r['pre'][8:]
        label=('fold' if rem=='f' else 'call' if rem=='c' else
               'new' if r['attack']=='1' else 'base_raise')
        out[label].append(r)
    return {k:{**score(v),'vs_fold':sum(cents(r)+200 for r in v)/100} for k,v in out.items()}

def contrasts(rows):
    out=defaultdict(list)
    for r in rows:
        if r['seat']=='1' and r['pre']=='r200r600c':
            a,b=re.findall('r[0-9]+|c|f',r['line'].split('/')[1])[:2]
            if a[0]=='r':
                chips=int(a[1:])-600
                out[chips,b[0]].append(r)
    return [dict(chips=chips,reply=act,**score(v),
                 vs_flop_fold=sum(cents(r)+600 for r in v)/100)
            for (chips,act),v in sorted(out.items())]

with (root.parent/'dolly-confirm/g5.csv').open() as f:
    historical=[r for r in csv.DictReader(f) if r['arm']=='calibrated']
with (root.parent/'dolly-acpc/paired-g5.csv').open() as f:
    early=[dict(seat=r['seat'],bb=r['acpc_bb'],pre=r['acpc_pre']) for r in csv.DictReader(f)]
assert len(early)==len(historical)==5000


def bins(rr):
    return {str(lo):score([r for r in rr if 100*lo<=abs(cents(r))<100*hi])
            for lo,hi in [(0,5),(5,10),(10,30),(30,100),(100,200),(200,201)]}

def ratio(k,n):
    # Linearized cluster SE, ratio of sums. Descriptive, no multiple testing correction.
    frac=sum(k)/sum(n)
    influence=[(p-frac*q)/statistics.mean(n) for p,q in zip(k,n)]
    hw=t.ppf(.975,len(n)-1)*statistics.stdev(influence)/len(n)**.5
    return [round(100*float(v),4) for v in (frac,frac-hw,frac+hw)]

def pressure_audit(rows):
    # Every postflop first bet by the other player following checks or an empty street.
    # Reopening raises are not included. Group by complete public path, not cards.
    buckets=defaultdict(list)
    for r in rows:
        p=int(r['seat'])
        parts=r['line'].split('/')
        for i,st in enumerate(parts[1:],1):
            moves=re.findall('r[0-9]+|c|f',st)
            if p==0 and moves[:1]!=['c']:continue
            pos=1-p
            if len(moves)<=pos or not moves[pos].startswith('r'):continue
            assert len(moves)>pos+1
            prev=[int(z) for z in re.findall(r'r([0-9]+)','/'.join(parts[:i]))]
            half=prev[-1] if prev else 100
            bet=int(moves[pos][1:])-half
            label='/'.join(parts[:i]+[''.join(moves[:pos+1])])
            buckets[(p,label,2*half,bet)].append((r,int(moves[pos+1]=='f')))
    out=[]
    for (seat,label,pot,bet),rr in sorted(buckets.items(),key=lambda item:(-len(item[1]),item[0])):
        f=sum(k for r,k in rr)
        k=[sum(a for r,a in rr if int(r['block'])==b) for b in range(20)]
        n=[sum(int(r['block'])==b for r,a in rr) for b in range(20)]
        out.append(dict(seat=seat,path=label,pot_bb=pot/100,bet_bb=bet/100,n=len(rr),
            folds=f,threshold=round(100*bet/(pot+bet),4),fold_pct=round(100*f/len(rr),4),
            ci95=ratio(k,n)[1:] if len(rr)>=50 else None,
            net_whole_hands=score([r for r,a in rr])['net']))
    return out

checks=[json.loads((root/f'check-{n}.json').read_text()) for n in range(2,11)]
for i,x in enumerate(checks):
    assert x['seats']==i+2 and x['stable']==x['changing']==64
    assert x['equivalent']+x['active']==128
    if i:assert x['equivalent']==128
summary={'checks':checks,'history':{'acpc':baseline(early),'calibrated':baseline(historical)}}
arms=('calibrated','d22')
table=[]
for opp,start,m,size in [('g5',13600000000,20,125),('holdem',13200000000,50,100),('final',13300000000,50,100)]:
    pairs={}
    values={k:[] for k in arms}
    for i in range(m if opp=='g5' else 10):
        path=root/(f'g5-{i}.csv' if opp=='g5' else f'matches-{opp}-{i}.csv')
        with path.open() as f:
            for r in csv.DictReader(f):
                a,b,s,p,d=r['arm'],int(r['block']),int(r['side']),int(r['seat']),int(r['deal'])
                j=d-start-b*size
                key=(a,b,s,j)
                assert key not in pairs and a in arms and s in (0,1) and 0<=j<size
                assert p==(j+s)%2 and 0<=b<m and (b if opp=='g5' else b//5)==i
                assert r['digest']==fp(d) and r['decisions']==r['supervised']
                if opp=='g5':validate_line(r)
                pairs[key]=r
    assert len(pairs)==4*m*size
    for b in range(m):
        block=dict(opponent=opp,block=b)
        for a in arms:
            block_net=0
            for side in (0,1):
                k=n=0
                history=[]
                for j in range(size):
                    r=pairs[a,b,side,j]
                    block_net+=cents(r)
                    pre=r['pre']
                    assert 0<=int(r['attack'])<=int(r['eligible'])<=int(a=='d22')
                    if r['eligible']=='1':
                        assert r['seat']=='1' and (pre=='r200r600f' or pre.startswith('r200r600r1800'))
                        if opp=='g5':
                            rng=random.Random(f'pressure/{608830000+2*b+side}/{j+1}')
                            assert int(r['attack'])==int(rng.betavariate(k+1,n-k+1)>2/3)
                    if r['attack']=='1':
                        assert re.fullmatch(r'r200r600r1800(c|f|r[0-9]+f)',pre)
                    if opp!='g5':continue
                    assert int(r['trials'])==len(history[-48:]) and int(r['raises'])==sum(history[-48:])
                    if r['seat']=='0':history.append(int(pre.startswith('r')))
                    if a=='d22':assert (int(r['prior_folds']),int(r['prior_n']))==(k,n)
                    if r['seat']=='1' and pre.startswith('r200r600r1800'):
                        folded=int(pre=='r200r600r1800f')
                        assert int(r['response'])==folded
                        k+=folded
                        n+=1
                    else:assert r['response']==''
            block[a]=block_net/(2*size)
            values[a].append(block[a])
        block['delta']=round(block['d22']-block['calibrated'],6)
        table.append(block)
    delta=[y-x for x,y in zip(values[arms[0]],values[arms[1]])]
    results=dict(delta=ci(delta),positive=sum(v>0 for v in delta),zero=delta.count(0),blocks=m)
    for a in arms:
        rows=[r for key,r in pairs.items() if key[0]==a]
        attacks=[r for r in rows if int(r['attack'])]
        direct=score(attacks)
        direct['folds']=sum(r['pre']=='r200r600r1800f' for r in attacks)
        direct['vs_fold']=round(direct['net']+2*len(attacks),2)
        direct['vs_matched']=sum(cents(r)-cents(pairs['calibrated',b,s,j]) for (arm,b,s,j),r in pairs.items() if arm==a and int(r['attack']))/100
        results[a]=dict(**score(rows),rate=ci(values[a]),paths=group(rows),
            btn=score([r for r in rows if r['seat']=='1']),bb=score([r for r in rows if r['seat']=='0']),
            attacks=direct,eligible=sum(int(r['eligible']) for r in rows),
            flop_edits=sum(int(r['edited']) for r in rows),decisions=sum(int(r['decisions']) for r in rows))
        if opp=='g5':
            results[a].update(after_call=streets(rows),funding=funding(rows),flop=contrasts(rows),baseline=baseline(rows))
            results[a]['when_contested']=score([r for r in attacks if r['response']=='0'])
            results[a]['responses']=dict(Counter(r['pre'] for r in attacks))
    if opp=='g5':
        changes=Counter()
        for b in range(m):
            for side in (0,1):
                exposed=False
                for idx in range(size):
                    x=pairs['calibrated',b,side,idx]
                    y=pairs['d22',b,side,idx]
                    edited=int(y['attack'])
                    if edited:
                        changes['same_fold']+=int(x['seat']=='1' and x['pre']=='r200r600f')
                        changes['first_exposure']+=int(not exposed)
                        exposed=True
                    if x['line']!=y['line']:
                        changes['different']+=1
                        if not edited:changes['indirect']+=1
                        if not exposed:changes['prior_divergence']+=1
        results['divergence']=dict(changes)
        results['btn_delta']=ci([sum(cents(pairs['d22',b,s,j])-cents(pairs['calibrated',b,s,j])
                  for s in (0,1) for j in range(size) if (s+j)%2==1)/size for b in range(m)])
        results['bb_delta']=ci([sum(cents(pairs['d22',b,s,j])-cents(pairs['calibrated',b,s,j])
                  for s in (0,1) for j in range(size) if (s+j)%2==0)/size for b in range(m)])
        results['bluff_vs_fold_per100']=ci([sum(cents(pairs['d22',b,s,j])+200
                  for s in (0,1) for j in range(size) if int(pairs['d22',b,s,j]['attack']))/(2*size) for b in range(m)])
        # Descriptive: the first attack time is selected by the candidate.
        # Report both sides of the paired sessions without dropping unexposed games.
        by_phase=defaultdict(list)
        for b in range(m):
            for side in (0,1):
                past=False
                for j in range(size):
                    y=pairs['d22',b,side,j]
                    stage='later' if past else 'first' if y['attack']=='1' else 'before_or_never'
                    for a in arms:
                        row=pairs[a,b,side,j]
                        by_phase[stage+'-'+a].append(row)
                    if y['attack']=='1':past=True
        def freq(rr):
            opened=[v for v in rr if v['seat']=='1' and re.match(r'r200[rcf]',v['pre'])]
            return dict(hands=len(rr),net=sum(cents(z) for z in rr)/100,opens=len(opened),
                        raises=sum(v['pre'].startswith('r200r600') for v in opened))
        results['phases']={k:freq(v) for k,v in by_phase.items()}
        for a in arms:
            results[a]['pressure']=freq([r for r in pairs.values() if r['arm']==a])
        changes_by_block=[]
        for b in range(m):
            sub=[r for r in pairs.values() if int(r['block'])==b]
            fa,fb=[freq([r for r in sub if r['arm']==arm]) for arm in arms]
            changes_by_block.append(100*(fb['raises']/fb['opens']-fa['raises']/fa['opens']))
        results['three_bet_pp']=ci(changes_by_block)
        problem=sorted({b for b in range(m) for s in (0,1)
                for i in range(size) if pairs['calibrated',b,s,i]['line']!=pairs['d22',b,s,i]['line']
                and not any(int(pairs['d22',b,s,h]['attack']) for h in range(i+1))})
        results['prior_divergent_blocks']=problem
        results['sensitivity']=ci([x for i,x in enumerate(delta) if i not in problem])
        pastrows=[v for k,v in pairs.items() if k[0]=='calibrated']
        results['prior_bins']=bins(historical)
        results['bins']=bins(pastrows)
        results['pooled_rate']=sum(cents(r) for r in historical+pastrows)/(len(historical)+len(pastrows))
        results['first100']=score([v for k,v in pairs.items() if k[0]=='calibrated' and k[3]<100])
        for arm in arms:
            pressure_rows=pressure_audit([v for k,v in pairs.items() if k[0]==arm])
            emit('pressure-'+arm+'.csv',encode(pressure_rows))
            results[arm]['pressure_nodes']=len(pressure_rows)
    summary[opp]=results
emit('blocks.csv',encode(table))
emit('summary.json',(json.dumps(summary,sort_keys=True,indent=2)+'\n').encode())
print('OK',len(table),'blocks')

