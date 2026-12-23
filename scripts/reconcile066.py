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


import glob,re,json,collections
def extract(h):
 seat=h['client_pos'];prev=0
 for street,line in enumerate(h['action'].split('/')):
  c=[100,50] if not street else [0,0]
  p=int(street==0)
  moves=re.findall('b[0-9]+|[ckf]',line)
  for i,m in enumerate(moves):
   if m.startswith('b'):
    v=int(m[1:])
    if v+prev==20000 and seat==p:
     pot=2*prev+sum(c)
     cost=max(c)-c[p]
     return street,(v-c[p]-cost)/(pot+cost),moves[i+1],h['winnings_chips'],h['key'],h['arm'],seat
    c[p]=v
   elif m=='c':c[p]=max(c)
   p=1-p
  prev+=min(c)

prefix='complete066'
for i in range(10):
    paths=list(Path('.').glob(f'*066-{i}/hands.json'))
    files=[json.loads(p.read_text()) for p in paths if p.parent.name!='complete066-'+str(i)]
    files.sort(key=lambda x:len(x['hands']))
    if not files:continue
    best=files[-1]
    for d in files:assert best['hands'][:len(d['hands'])]==d['hands']
    print(i,len(best['hands']),best.get('verified_decisions'),stats(best['hands'])['net'],sum(x['client_pos'] for x in best['hands']))
    if len(best['hands'])==200 and best.get('verified_decisions'):
        root=Path(f'complete066-{i}')
        root.mkdir(exist_ok=True)
        (root/'hands.json').write_text(json.dumps(best))
sessions={}
for i in range(10):
    if Path(f'{prefix}-{i}/hands.json').exists():
        sessions[i]=audit(i)
        print(i,stats(sessions[i][0])['net'],sessions[i][1])
out={'run':51423653190,'session_net':{i:stats(v[0])['net'] for i,v in sessions.items()}}
for label,ids in [('first',range(5)),('second',range(5,10)),('total',range(10))]:
    if not all(i in sessions for i in ids):continue
    h=[x for i in ids for x in sessions[i][0]]
    nets=[stats(sessions[i][0])['net'] for i in ids]
    m=statistics.mean(nets)/200
    err=(2.77645 if len(ids)==5 else 2.26216)*statistics.stdev(nets)/200/len(ids)**.5
    assert len({tuple(tuple(x['decisions'][0]['view']['hole_cards']) for x in sessions[i][0] if x['decisions']) for i in ids})==len(ids)
    edits=[x for x in h if x['river053']]
    shoves=[x for x in h if extract(x)]
    assert all(x['client_pos']==1 and len(x['action'].split('/'))==4 for x in edits)
    groups={}
    for k in ['1.0.call.0','1.0.call.3','1.1.call.1']:
        e=[x for x in edits if x['river053']==k]
        groups[k]=dict(stats(e),actions=collections.Counter(x['action'].split('/')[-1] for x in e))
    assert sum(v['n'] for v in groups.values())==len(edits)
    result=dict(stats(h),bb100=m,ci95=[m-err,m+err],verified=sum(sessions[i][1] for i in ids),
        bb=stats([x for x in h if not x['client_pos']])['net'],sb=stats([x for x in h if x['client_pos']])['net'],
        shoves=stats(shoves),unchanged_by_river_rule=len(h)-len(edits),edits=stats(edits),rules=groups,
        capped20=sum(max(-2000,min(2000,x['winnings_chips'])) for x in h))
    result['sb_after_limp_raise_call']=stats([x for x in h if x['client_pos']==1 and x['action'].startswith('cb300c')])
    result['sb_after_limp_raise_fold']=stats([x for x in h if x['client_pos']==1 and x['action'].startswith('cb300f')])
    assert result['net']==result['sb']+result['bb']
    result['sb_count']=sum(x['client_pos'] for x in h)
    result['mode060']=sum(x['value060'] for x in h)
    result['edits061']=stats([x for x in h if x['rule061']])
    result['extra054']=dict(collections.Counter(str(x['sb054']) for x in h))
    result['bb_vs_min']=stats([x for x in h if x['client_pos']==0 and x['action'].startswith('b200c')])
    rules={
  "0.call.3": "value",
  "0.raise_to.1": "half",
  "0.raise_to.4": "value",
  "1.raise_to.0": "quarter",
  "1.raise_to.1": "quarter",
  "1.raise_to.2": "quarter"
}
    result['edits064']=stats([x for x in h if x['turn064']])
    result['turn_groups']={k:dict(stats([x for x in h if x['turn064']==k]),action=v) for k,v in rules.items()}
    assert sum(v['n'] for v in result['turn_groups'].values())==result['edits064']['n']
    assert all(x['active062'] and not x['client_pos'] and len(x['action'].split('/'))>=3 for x in h if x['turn064'])
    result['active062']=sum(x['active062'] for x in h)
    result['lead062']=stats([x for x in h if x['lead062']])
    result['interruptions']={i:json.loads(Path(f'{prefix}-{i}/hands.json').read_text())['interruptions'] for i in ids}
    seen=[x for x in h if x['review066']]
    declined=[x for x in seen if x['review066']['fold']]
    for x in declined:
        d=x['review066']
        assert x['action'].endswith('f') and x['winnings_chips']==-100*d['paid'] and d['p']+.025<d['price']
    result['reviewed']=len(seen)
    result['declined']=stats(declined)
    result['declined_cost_chips']=round(sum(x['review066']['cost']*100 for x in declined))
    result['declined_jams']=sum(x['review066']['x'][5] for x in declined)
    result['called_jams']=stats([x for x in seen if x['review066']['x'][5] and x['decisions'][-1]['sent']=='c'])
    result['value065']=stats([x for x in h if x['value065']])
    print(label,{k:v for k,v in result.items() if k not in ('rules','edits')})
    out[label]=result
if len(sessions)==10:Path('results066.json').write_text(json.dumps(out,indent=2))



