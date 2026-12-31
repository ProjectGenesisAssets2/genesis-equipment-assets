"""Independent audit. Input names and execution are documented in research/dolly21."""
from collections import Counter, defaultdict
from zipfile import ZipFile
from pathlib import Path
import json, sys, csv, io, hashlib
import numpy as np
from scipy.stats import t

def read(path,tag='d21-'):
    return ZipFile(tag+path[:-4]+'.zip').read(path)


def checksum(content):
    return hashlib.sha256(content).hexdigest()


def ci(strata):
    arr=np.asarray(strata,dtype=float)
    avg=arr.mean()
    v=arr.var(axis=1,ddof=1)/arr.shape[1]
    if not v.sum():return [avg,avg,avg]
    df=v.sum()**2/(v@v)*(arr.shape[1]-1)
    width=float(t.ppf(.975,df))*np.sqrt(v.sum())/len(v)
    return [avg,avg-width,avg+width]


def collect():
    fit=ZipFile('res-d21-fit.zip')
    sources=json.loads(fit.read('d21-sources.json'))
    counts=defaultdict(lambda:np.zeros(5,dtype=np.int64))
    observed={}
    for j in range(20):
        name=f'scout-{j}.json'
        panel=json.loads(ZipFile('d21-'+name[:-5]+'.zip').read(name))
        assert panel['batch']==j and len(panel['trace'])==2
        assert all(len(stage)==8 for stage in panel['trace'])
        for k,v in panel['counts'].items():
            counts[k]+=np.asarray(v)
    raw={k:v.tolist() for k,v in counts.items()}
    assert raw==json.loads(fit.read('dolly21-range.json'))
    observed['likelihood_events']=sum(sum(v) for k,v in raw.items() if k.count('/')==1)
    counters={'fit':Counter(),'calibration':Counter()}
    decks=set()
    for j in range(20):
        name=f'paired-{j}.json'
        data=ZipFile('d21-'+name[:-5]+'.zip').read(name)
        assert checksum(data)==sources[name]
        rows=json.loads(data)
        assert len(rows)==2400
        for h,(deal,family,digest,base,seq) in enumerate(rows):
            assert deal==4100000000+10000*j+h and family==h//200%3
            assert digest not in decks
            decks.add(digest)
            stat=counters['fit' if h<1800 else 'calibration']
            stat['deals']+=1
            stat['states']+=len(seq)
            prev=0
            for step,x,y in seq:
                assert step>prev and y[str(x[0])]==base and '1' in y
                assert 0<x[38]<=1.0000000001
                prev=step
                stat['alternatives']+=len(y)-1
                if '0' in y:assert y['0']==-x[14]
                stat['extra_rollouts']+=len(y)-1-int('0' in y and x[0]!=0)
    assert len(decks)==48000 and counters['fit']['states']==json.loads(fit.read('dolly21.json'))['train_states']
    return dict(**observed,**counters),decks


def forecast():
    # Equal-weight block-mean errors. Each synthetic hand supplies at most one forecast.
    rows=defaultdict(list)
    seen=set()
    hashes={}
    metrics=['posterior','uniform64','uniform384']
    for n in range(2,11):
        content=ZipFile(f'd21-forecast-{n-2}.zip').read(f'forecast-{n}.csv')
        hashes[n]=checksum(content)
        for r in csv.DictReader(io.StringIO(content.decode())):
            deal=int(r['deal'])
            assert int(r['players'])==n and deal not in seen
            seen.add(deal)
            y=float(r['share'])
            rows[n,r['regime'],int(r['block'])].append([(float(r[k])-y)**2 for k in metrics])
    result={}
    for family in ('all','stable','changing','unseen','pressure'):
        groups=[]
        count=0
        for mode in ('stable','changing','unseen','pressure'):
            if family not in ('all',mode):continue
            for n in range(2,11):
                blocks=[]
                for b in range(6):
                    v=rows[n,mode,b]
                    assert v
                    count+=len(v)
                    blocks.append(np.mean(v,axis=0))
                groups.append(blocks)
        m=np.array(groups)
        out={k:ci(m[:,:,i]) for i,k in enumerate(metrics)}
        for j,k in enumerate(metrics[1:],1):
            out['delta_vs_'+k]=ci(m[:,:,0]-m[:,:,j])
        result[family]=dict(out,opportunities=count)
    return dict(deals=43200,forecasts=len(seen),summary=result,sha256=hashes)


def check(x,y):
    assert np.allclose(x,y,atol=1e-7,rtol=1e-12), (x,y)


def assess(previous,tag='d21-'):
    z=ZipFile(tag+'results.zip')
    robust=tag=='rb-'
    arms=3 if robust else 8
    target='robust' if robust else 'd21'
    report=json.loads(z.read('results.json'))
    manifest=json.loads(z.read('sha.json'))
    assert len(manifest)==56 and len(report)==43
    groups=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    decks=set()
    lookup={}
    count=0
    for name,sha in sorted(manifest.items()):
        raw=read(name,tag)
        assert checksum(raw)==sha
        mode,idx=name[:-4].split('-')
        key=idx if mode=='panel' else mode
        unique=set()
        for r in csv.DictReader(io.StringIO(raw.decode())):
            deal=int(r['deal'])
            arm=r['arm']
            digest=r['deck']
            ident=deal,arm,int(r['seat'])
            assert ident not in unique
            unique.add(ident)
            if deal not in lookup:
                assert digest not in decks and digest not in previous
                decks.add(digest)
                lookup[deal]=digest
            assert lookup[deal]==digest
            bb=float(r['bb'])
            assert bb>=-float(r.get('depth',200))-1e-7
            groups[key][arm][int(r['block'])].append(
                (bb,int(r['loss_stack']),int(r['intervene']),int(r['jam']),int(r['decisions'])))
            count+=1
        assert len(unique)==arms*(3000 if mode=='panel' else 1000)
    assert len(decks)==118000 and count==128000*arms
    for key,arms in report.items():
        keys={'stable':range(9),'changing':range(9,18),'unseen':range(18,27),
              'pressure':range(27,36),'primary':range(18)}.get(key,[key])
        stats={}
        assert len(arms)==(3 if robust else 8)
        for a,r in arms.items():
            entries=[groups[str(j)][a] for j in keys]
            t=np.array([[v[b] for b in sorted(v)] for v in entries])
            bb=t[:,:,:,0]
            for k,v in dict(hands=bb.size,net=bb.sum(),gross_won=np.maximum(0,bb).sum(),
                            gross_lost=-np.minimum(0,bb).sum(),large=(bb<=-30).sum(),
                            stacks=t[:,:,:,1].sum(),corrections=t[:,:,:,2].sum(),
                            jams=t[:,:,:,3].sum(),decisions=t[:,:,:,4].sum()).items():
                check(v,r[k])
            stats[a]=100*t[:,:,:,:2].mean(axis=2)
            check(ci(stats[a][:,:,0]),r['bb100'])
        for a,r in arms.items():
            for ix,k in enumerate((target+'_minus_arm','stack_delta100')):
                check(ci((stats[target]-stats[a])[:,:,ix]),r[k])
    assert not decks&previous
    previous.update(decks)
    return dict(trajectories=count,unique_decks=len(decks),verified_cells=len(report),
                sources=len(manifest),overlap_previous=0)


def cross():
    source={}
    rows=defaultdict(list)
    decks=set()
    for shard in range(9):
        z=ZipFile(f'd21-response-{shard}.zip')
        content=z.read(f'response-{shard}.csv')
        source[shard]=dict(sha256=checksum(content),
                           search=json.loads(z.read(f'response-{shard}.json')))
        hits=defaultdict(set)
        for r in csv.DictReader(io.StringIO(content.decode())):
            n,block,deal=int(r['n']),int(r['block']),int(r['deal'])
            assert n==shard+2 and 0<=block<12
            assert deal//100==(4320000000+shard*100000+20000)//100+block
            hits[deal].add((r['deck'],int(r['seat'])))
            rows[shard,r['target'],r['arm'],block].append((float(r['bb']),int(r['stack'])))
        for h in hits.values():
            assert len(h)==1
            digest=next(iter(h))[0]
            assert digest not in decks
            decks.add(digest)
        assert len(hits)==1200
    def summarize(indices,target):
        results={}
        mat={}
        for arm in ('d21','downside'):
            arr=np.array([[rows[j,target,arm,k] for k in range(12)] for j in indices])
            assert arr.shape==(len(indices),12,100,2)
            mat[arm]=arr[:,:,:,0].sum(axis=2)
            results[arm]=dict(bb100=ci(mat[arm]),hands=len(indices)*1200,
                           net=arr[:,:,:,0].sum(),stacks=int(arr[:,:,:,1].sum()))
        results['d21_minus_downside']=ci(mat['d21']-mat['downside'])
        return results
    table={}
    for target in ('d21','downside'):
        table[target]={'overall':summarize(range(9),target)}
        for j in range(9):table[target][j+2]=summarize([j],target)
    return dict(decks=len(decks),cross=table,source=source)


if __name__=='__main__':
    audit,decks=collect()
    output={'training':audit}
    if 'partial' not in sys.argv:
        output['forecast']=forecast()
        output['evaluation']=assess(decks)
        if 'original' not in sys.argv:
            output['response']=cross()
            output['robust']=assess(decks,'rb-')
    print(json.dumps(output,indent=2,allow_nan=False))