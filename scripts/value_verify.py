"""Independent replay of accounting and confidence intervals from Actions CSV ZIPs.
Supply original test artifacts saved as v1-*.zip, v2-*.zip and v3-*.zip
in the working directory. For openings save the artifacts as op-*.zip.
"""
from collections import defaultdict
import sys, hashlib, csv, io, json
from zipfile import ZipFile
from pathlib import Path
import numpy as np
from scipy.stats import t

def ci(strata):
    arr=np.asarray(strata)
    mean=arr.mean()
    v=arr.var(axis=1,ddof=1)/arr.shape[1]
    if not v.sum():
        return [mean,mean,mean]
    df=v.sum()**2/(v@v)*(arr.shape[1]-1)
    half=t.ppf(.975,df)*np.sqrt(v.sum())/len(v)
    return [mean,mean-half,mean+half]


def close(x,y):
    assert np.allclose(x,y,atol=1e-7,rtol=1e-12), (x,y)


def trial(tag, all_decks):
    path=ZipFile(tag+'-results.zip')
    report=json.loads(path.read('results.json'))
    manifest=json.loads(path.read('sha.json'))
    assert len(manifest)==47
    nrows=0
    blocks=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    diagnostic={}
    decks=set()
    arms=7 if tag=='v3' else 6
    lookup={}
    differences=defaultdict(lambda:defaultdict(int))
    for file,checksum in manifest.items():
        content=ZipFile(tag+'-'+file.replace('.csv','.zip')).read(file)
        assert hashlib.sha256(content).hexdigest()==checksum
        mode,num=file.split('.')[0].split('-')
        k=num if mode=='panel' else mode
        seen=set()
        records={}
        for row in csv.DictReader(io.StringIO(content.decode())):
            deal,arm,p,h=int(row['deal']),row['arm'],int(row['seat']),row['deck']
            if deal in lookup:
                assert lookup[deal]==h
            else:
                assert h not in decks
                lookup[deal]=h
            if h not in decks:
                assert h not in all_decks
                all_decks.add(h)
                decks.add(h)
            pair=(deal,arm,p)
            assert pair not in seen
            seen.add(pair)
            if tag=='v3':
                fields=tuple(v for k,v in row.items() if k!='arm')
                key=deal,p
                if arm in ('call','raw'):
                    records[key,arm]=fields
                if arm=='downside':
                    for candidate in ('call','raw'):
                        differences[mode][candidate]+=int(fields!=records.pop((key,candidate)))
            bb=float(row['bb'])
            assert bb >= -float(row.get('depth','200'))-1e-7
            blocks[k][arm][int(row['block'])].append((bb,int(row['loss_stack']),row['deck']))
            nrows+=1
        assert not records
        assert len(seen)==arms*(3000 if mode=='panel' else 1000)
    assert len(decks)==91000 and nrows==101000*arms
    first={'v1':'value','v2':'risk','v3':'call'}[tag]
    for k,data in report.items():
        keys={'stable':range(9),'changing':range(9,18),'primary':range(18),
              'unseen':range(18,27)}.get(k,[k])
        stats={}
        for arm,r in data.items():
            rows=[list(blocks[str(j)][arm][b] for b in sorted(blocks[str(j)][arm])) for j in keys]
            bb=np.array([[[z[0] for z in block] for block in cell] for cell in rows])
            losses=np.array([[[z[1] for z in block] for block in cell] for cell in rows])
            for m,v in dict(hands=bb.size,net=bb.sum(),gross_won=np.maximum(0,bb).sum(),
                            gross_lost=-np.minimum(0,bb).sum(),large=(bb<=-30).sum(),
                            stacks=losses.sum()).items():
                close(v,r[m])
            stats[arm]=bb.mean(axis=2)*100,losses.mean(axis=2)*100
            close(ci(stats[arm][0]),r['bb100'])
        for arm,r in data.items():
            for ix,field in enumerate((first+'_minus_arm','stack_delta100')):
                close(ci(stats[first][ix]-stats[arm][ix]),r[field])
        if k in ('holdem','duel','primary','unseen','stable','changing'):
            diagnostic[k]={}
            for arm in ('value','ev','076','downside','final'):
                combined[k][arm].extend(stats[arm][0])
            if 'raw' in stats:
                diagnostic[k]['raw_minus_downside']=ci(stats['raw'][0]-stats['downside'][0])
            for arm in data:
                if arm!='value':
                    diagnostic[k]['value_minus_'+arm]=ci(stats['value'][0]-stats[arm][0])
    return dict(rows=nrows,decks=len(decks),files=len(manifest),contrasts=diagnostic,nonidentical_rows=differences)


def buttons(all_decks):
    stats={}
    for match,start in [('holdem',1600000000),('duel',1610000000)]:
        rows=[]
        hashes={}
        for b in range(10):
            f=f'{match}-{b}.csv'
            raw=ZipFile('op-'+f[:-4]+'.zip').read(f)
            hashes[f]=hashlib.sha256(raw).hexdigest()
            for r in csv.DictReader(io.StringIO(raw.decode())):
                assert int(r['deal'])==start+len(rows)
                assert int(r['block'])==len(rows)//100 and r['deck'] not in all_decks
                all_decks.add(r['deck'])
                rows.append(r)
        assert len(rows)==5000
        values={key:np.array([float(r[key]) for r in rows]) for key in ('base','fold','two','three')}
        mask=np.array([int(r['eligible'])==1 for r in rows])
        assert (values['fold'][mask]==-.5).all()
        stats[match]=dict(eligible=int(mask.sum()),buttons=len(rows),sha256=hashes)
        for a,x in values.items():
            assert np.all(x[~mask]==values['base'][~mask])
            change=x-values['base']
            stats[match][a]=dict(bb100=ci([x.reshape(50,100).sum(1)]),
                delta=ci([change.reshape(50,100).sum(1)]),net=x.sum(),eligible_net=x[mask].sum(),
                stacks=int((x==-200).sum()),large=int((x<=-30).sum()))
    return stats


decks=set()
combined=defaultdict(lambda:defaultdict(list))
result={}
for arg in sys.argv[1:] or ['v1','v2','v3','op']:
    result[arg]=buttons(decks) if arg=='op' else trial(arg,decks)
if all(k in result for k in ['v1','v2','v3']):
    pooled={}
    for k, cells in combined.items():
        pooled[k]={a:ci(x) for a,x in cells.items()}
        for a in cells:
            if a!='value':
                pooled[k]['value_minus_'+a]=ci(np.array(cells['value'])-np.array(cells[a]))
    result['pooled']=pooled
    result['unique_decks']=len(decks)
print(json.dumps(result,indent=2))
