"""Verify PHHS accounting and group duplicate ACPC decks before imitation."""
import csv,sys,json,hashlib,zipfile,os,re,collections,time
from pathlib import Path
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from acpc_features import tokens,features,category,CARDS
import eval7
BASE=Path('research/dolly-acpc')
raw=Path('raw')
def digest(b):return hashlib.sha256(b).hexdigest()

def play(line,hero):
    actions=line[12:-2].split("', '")
    assert actions[0].startswith('d dh p1 ') and actions[1].startswith('d dh p2 ')
    hs=[tokens(a[8:]) for a in actions[:2]]
    assert len(set(hs[0]+hs[1]))==4 and len(hs[0])==len(hs[1])==2
    c=[100,50]
    offset=0
    events=[]
    board=()
    actor=1
    fold=-1
    stop=False
    last=100
    rows=[]
    for a in actions[2:]:
        if a.startswith('d db '):
            assert c[0]==c[1] and fold<0 and (stop or c[0]==20000)
            offset=c[0]
            board+=tokens(a[5:])
            assert len(board) in (3,4,5) and len(set(hs[0]+hs[1]+board))==4+len(board)
            last=100
            actor=0
            stop=c[0]==20000
            continue
        parts=a.split()
        p=int(parts[0][1])-1
        if parts[1]=='sm':
            assert stop and (len(parts)==2 or set(tokens(parts[2]))==set(hs[p]))
            continue
        assert p==actor and not stop and fold<0 and c[p]<20000
        high=max(c)
        price=0.
        if parts[1]=='f':
            assert c[p]<high
            k=0
            target=c[p]
            fold=p
        elif parts[1]=='cc':
            k=1
            target=high
            stop=(c[p]<high and bool(events)) or (bool(events) and events[-1][1]==len(board))
        else:
            assert parts[1]=='cbr'
            target=offset+int(parts[2])
            assert high<target<=20000 and (target-high>=last or target==20000)
            last=target-high
            k=3 if target==20000 else 2
            price=(target-high)/(2*high)
        if p==hero:
            rows.append((*features(hs[p],board,p,[v/100 for v in c],events),category(k,price)))
        events.append((p,len(board),k,price))
        c[p]=target
        actor=1-p
    if fold>=0:
        net=c[fold]*(1 if fold==1 else -1)
    else:
        assert stop and c[0]==c[1] and len(board)==5
        u,v=(eval7.evaluate([CARDS[k] for k in hand+board]) for hand in hs)
        net=((u>v)-(u<v))*c[0]
    return rows,net

def extract(data):
    name,group,test=data
    lines=(raw/name).read_text().strip().split('\n\n')
    rows=[]
    net=0
    assert len(lines)==3000
    for i,rec in enumerate(lines):
        try:
            parts=rec.splitlines()
            assert len(parts)==11 and parts[0]==f'[{i+1}]' and parts[8]==f'hand = {i}'
            assert parts[1:7]==["variant = 'NT'",'ante_trimming_status = false','antes = [0, 0]','blinds_or_straddles = [50, 100]','min_bet = 100','starting_stacks = [20000, 20000]']
            names=parts[9][12:-2].split("', '")
            assert len(names)==2
            p=names.index('Slumbot_2pn_2017')
            choices,first=play(parts[7],p)
            assert parts[10]==f'_results = [{first}, {-first}]'
            net+=first*(1-2*p)
            rows.extend(choices)
        except Exception:
            print(name,i,rec,flush=True)
            raise
    assert len(rows)>=3000
    tag=name[:-5]
    np.savetxt('data/'+tag+'.csv.gz',np.array(rows,dtype=np.float32),delimiter=',',fmt='%.9g')
    return [name,group,'test' if test else 'fit',len(lines),len(rows),net/100]

if __name__=='__main__':
    t=time.monotonic()
    Path('data').mkdir(exist_ok=True)
    hashes=json.loads((BASE/'sha.json').read_text())
    assert len(hashes)==203
    files=[]
    for name,sha in sorted(hashes.items()):
        buf=(raw/name).read_bytes()
        assert digest(buf)==sha
        deals=re.findall(rb"d dh p[12] (....)",buf)
        assert len(deals)==6000
        # Identical private deals in reused competition series get the same key.
        # Canonicalize both seat order and card order before hashing an entire block.
        group=digest(b''.join(sorted(b''.join(sorted(deals[j][k:k+2] for j in (i,i+1) for k in (0,2))) for i in range(0,len(deals),2))))
        files.append((name,group,int(group[:8],16)%5==0))
    print('match groups',len(set(x[1] for x in files)),collections.Counter(x[2] for x in files),flush=True)
    with ProcessPoolExecutor(max_workers=3) as pool,open('series.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['file','group','split','hands','decisions','historical_bb'])
        for index,row in enumerate(pool.map(extract,files)):
            w.writerow(row)
            if index%10==0:print(index,row[2:5],time.monotonic()-t,flush=True)
