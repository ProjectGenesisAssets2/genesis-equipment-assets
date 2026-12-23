"""Reconcile server results with committed chips, seat and observed history."""
from pathlib import Path
import sys
import json,re,statistics
def stats(h):
    x=[r['winnings_chips'] for r in h]
    return dict(n=len(x),net=sum(x),gains=sum(max(v,0) for v in x),losses=sum(max(-v,0) for v in x),
        wins=sum(v>0 for v in x),ties=x.count(0),lost=sum(v<0 for v in x),busts=x.count(-20000),full_wins=x.count(20000))

def audit(batch):
    data=json.loads(Path(f'{prefix}-{batch}/hands.json').read_text())
    assert data['batch']==batch and len(data['hands'])==200
    hands=data['hands']

    count=0
    shoves=0
    for i,h in enumerate(hands):
        assert i==h['hand']
        seat=h['client_pos'];v=h['winnings_chips']
        paid=[0,0];fold=None
        it=iter(h['decisions'])
        for street,history in enumerate(h['action'].split('/')):
            p=int(street==0)
            c=[100,50] if not street else [0,0]
            moves=re.findall('b[0-9]+|[ckf]',history)
            assert ''.join(moves)==history
            for move in moves:
                assert fold is None
                if p==seat:
                    d=next(it);count+=1
                    assert d['sent']==move and d['view']['client_pos']==p
                if move=='f':fold=p
                elif move=='c':c[p]=max(c)
                elif move=='k':assert c[p]==max(c)
                else:
                    c[p]=int(move[1:])
                    if p==seat and c[p]+paid[p]==20000:shoves+=1
                p=1-p
            paid=[x+y for x,y in zip(paid,c)]
        assert next(it,None) is None
        if fold is None:assert v in (-paid[seat],0,paid[1-seat])
        else:assert v==(-paid[seat] if fold==seat else paid[1-seat])
    assert count==data['verified_decisions']

    assert abs(sum(h['winnings_chips'] for h in hands)/200-data['stats']['bb_per_100'])<1e-9
    assert all(h['client_pos'] in (0,1) for h in hands)
    return hands,count,shoves



def metrics(rows):
    x=[r[2] for r in rows]
    assert all(abs(v)<=20000 for v in x)
    return dict(n=len(x),net=sum(x),bb100=sum(x)/len(x),wins=sum(v>0 for v in x),losses=sum(v<0 for v in x),ties=x.count(0),
                won_full=x.count(20000),lost_full=x.count(-20000),excluding_full=sum(v for v in x if abs(v)<20000),
                gross_gain=sum(max(v,0) for v in x),gross_loss=sum(max(-v,0) for v in x),
                sb_count=sum(r[1] for r in rows),sb_net=sum(r[2] for r in rows if r[1]),decisions=sum(r[3] for r in rows),new_folds=sum(r[5] for r in rows))
out={}
for key,name,seed,run in [('duel5k','066 vs RC040',16000000,51435990779),('holdem5k','066 vs HoldemBot',16100000,51436093637),('rcpo5k','RC040 vs HoldemBot',16100000,51436379946),('rcslum5k','RC040 vs Slumbot',None,51436490673),('slum5k','066 vs Slumbot',None,51436065752)]:
    rows=[]
    if seed:
        for j in range(5):
            path=Path(f'{key}-{j}/rows.json')
            if not path.exists():break
            batch=json.loads(path.read_text())
            assert len(batch)==1000
            rows.extend(batch)
        assert all(r[0]==seed+i and r[1]==i%2 for i,r in enumerate(rows))
    else:
        sig=set()
        jams={'initiated':[],'called_full_win_loss':[],'declined_by_model':[]}
        for j in range(25):
            files=[(p,json.loads(p.read_text())) for p in Path('.').glob(f'{key}*-{j}/hands.json')]
            if not files:continue
            path,data=max(files,key=lambda z:(len(z[1]['hands']),bool(z[1].get('verified_decisions'))))
            for p,d in files:assert data['hands'][:len(d['hands'])]==d['hands']
            print(key,j,len(data['hands']),sum(h['winnings_chips'] for h in data['hands']),data.get('interruptions'))
            if len(data['hands'])!=200 or not data.get('verified_decisions'):continue
            prefix=path.parent.name.rsplit('-',1)[0]
            hh,count,_=audit(j)
            sig.add(tuple(tuple(h['decisions'][0]['view']['hole_cards']) for h in hh if h['decisions']))
            for h in hh:
                d=h['review066']
                if d and d['fold']:assert h['action'].endswith('f') and h['winnings_chips']==-100*d['paid']
                if d and d['fold'] and d['x'][5]:jams['declined_by_model'].append(h)
                if h['decisions']:
                    last=h['decisions'][-1]
                    action=last['sent']
                    if action.startswith('b'):
                        paid=0
                        for line in last['view']['action'].split('/')[:-1]:
                            bets=[int(b) for b in re.findall('b([0-9]+)',line)]
                            paid+=max(bets,default=(100 if not paid else 0))
                        if paid+int(action[1:])==20000:jams['initiated'].append(h)
                    elif action=='c' and abs(h['winnings_chips'])==20000:jams['called_full_win_loss'].append(h)
                rows.append([j*200+h['hand'],h['client_pos'],h['winnings_chips'],len(h['decisions']),0,bool(d and d['fold'])])
        assert len(sig)*200==len(rows)
        assert sum(abs(h['winnings_chips'])==20000 for hh in jams.values() for h in hh)==sum(abs(r[2])==20000 for r in rows)
    if rows: print(name,metrics(rows))
    if len(rows)!=5000:continue
    assert len(set(r[0] for r in rows))==5000
    sessions=[metrics(rows[j:j+200])['net'] for j in range(0,5000,200)]
    groups=[metrics(rows[j:j+1000]) for j in range(0,5000,1000)]
    m=metrics(rows)
    err=2.0639*statistics.stdev(sessions)/1000
    out[name]=dict(run=run,total=m,blocks=groups,sessions=sessions,ci95_bb100=[m['bb100']-err,m['bb100']+err])
    if not seed:out[name]['jams']={k:stats(hh) for k,hh in jams.items()}
    print([g['net'] for g in groups],out[name]['ci95_bb100'])
if len(out)==5:Path('bench5k.json').write_text(json.dumps(out,indent=2))
