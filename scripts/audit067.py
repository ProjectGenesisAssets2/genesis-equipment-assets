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



"""Anonymous external evaluation of Dolly RC040. No retries."""
from learn026 import actor,digest,frozen,encode_action,post_json,ENDPOINTS,P,json,time
from learn061 import RC,menu,action_for_slot,np
from learn026 import SLUMBOT_SPEC
assert SLUMBOT_SPEC.stack==20000 and SLUMBOT_SPEC.big_blind==100
class Control(RC):
    def begin(self,seat):
        self.table.begin(seat,[20000,20000],100)
    def finish(self,v):
        self.table.finish(v)
    def act(self,s):
        raw=np.asarray(s.raw.information_state_tensor())
        h=list(map(int,np.flatnonzero(raw[2:54])))
        b=list(map(int,np.flatnonzero(raw[54:106])))
        legal=list(menu(s))
        same=2 in legal and menu(s)[2]==20000
        if same:legal[legal.index(2)]=3
        a=self.table.decide(h,b,set(),list(map(int,s._contributions)),legal)
        return action_for_slot(s,2 if same and a==3 else a)
from poker_lab.slumbot_benchmark import _validate_response,_statistics
from poker_lab.slumbot import state_from_response
from urllib.error import HTTPError
import os
"""Anonymous external evaluation of Dolly 066. No retries."""
from learn026 import actor,digest,frozen,encode_action,post_json,ENDPOINTS,P,json,time
from train066 import RangeBot as Candidate
rules=json.loads(P("research/dolly2-066/policy066.json").read_text())
assert len(rules['weights'])==16
from poker_lab.slumbot_benchmark import _validate_response,_statistics
from poker_lab.slumbot import state_from_response
from urllib.error import HTTPError
import os
def encode(s,a):
    return encode_action(a,facing_bet=s._contributions[s.current_player()]<max(s._contributions))

def verify(a,b,field):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),field
        for k in a:verify(a[k],b[k],field+'.'+str(k))
    elif isinstance(a,(list,tuple)):
        assert len(a)==len(b),field
        for i,(x,y) in enumerate(zip(a,b)):verify(x,y,field+'.'+str(i))
    elif isinstance(a,float):
        assert abs(a-b)<1e-10,(field,a,b)
        if a!=b:print('float roundoff',field,abs(a-b))
    else:assert a==b,(field,a,b)

import collections,csv
from train066 import strength,context,HoldemState,spec
from dolly_behavior060 import review,unit
unit()
# Repeat initial decisions for identical public observations in independent deals.
seen={}
probes=0
for i in range(2000):
    s=HoldemState.new(1867000000+i,spec)
    key=tuple(np.flatnonzero(s.raw.information_state_tensor()[2:54]))
    if key in seen:
        def initial(t):
            b=Candidate('probe067',rules)
            b.begin()
            return b.act(t)
        assert initial(s)==initial(seen[key])
        probes+=1
        if probes==32:break
    seen[key]=s
assert probes==32
trace={}
def wrap(cls,fn):
    def instrument(self,s):
        m=fn(self,s)
        trace[cls.__module__+'.'+cls.__name__]=encode(s,m)
        return m
    return instrument
for cls in Candidate.__mro__:
    if 'act' in cls.__dict__:cls.act=wrap(cls,cls.act)
counts=collections.Counter()
groups=collections.defaultdict(list)
risk=collections.Counter()
sample=[]
out={'probes':probes}
with open('decisions067.csv','w',newline='') as dst:
    w=csv.writer(dst)
    w.writerow('version batch hand step seat street cards board history pot paid cost stack min max q price model proposed stages sent net'.split())
    for ver,prefix,expected in [(66,'slum5k',-148421),(40,'rcslum5k',-306600)]:
        n=net=decisions=0
        for batch in range(25):
            hands,count,shoves=audit(batch)
            bot=Candidate(f'slumbot066-bench5k-{batch}',rules) if ver==66 else Control()
            for h in hands:
                n+=1
                seat=h['client_pos']
                v=h['winnings_chips']
                net+=v
                if ver==66:bot.begin()
                else:bot.begin(seat)
                kind='other'
                last=None
                for j,d in enumerate(h['decisions']):
                    decisions+=1
                    view=d['view']
                    s=state_from_response(view)
                    c=context(s)
                    assert c.hero==seat and c.bb==100 and c.effective==20000
                    trace.clear()
                    m=bot.act(s)
                    sent=encode(s,m)
                    assert sent==d['sent']
                    q=float(strength(s,512)) if ver==66 else None
                    target=None
                    if m.kind=='raise_to':
                        target=m.amount+s._street_start[seat]
                        assert c.low<=target<=min(c.effective,c.high)
                    elif m.kind=='call':assert c.can_call
                    else:assert m.kind=='fold' and c.can_fold
                    info=bot.review066 if ver==66 and c.cost and (s.street==3 or c.current==20000) else None
                    w.writerow([ver,batch,h['hand'],j,seat,s.street,''.join(view['hole_cards']),''.join(view['board']),view['action'],sum(c.paid),c.paid[seat],c.cost,c.effective-c.paid[seat],c.low,c.high,q,c.cost/c.pot,info and info['p'],next(iter(trace.values()),sent),json.dumps(trace),sent,v])
                    if ver!=66:continue
                    before=trace['dolly_behavior060.Mixin']
                    if sent!=before:
                        counts['changed_after_060']+=1
                        if target is not None and review(c,m.kind,target,q).target!=target:
                            counts['outside_060']+=1
                            risk[next(k for k in reversed(trace) if trace[k]!=before and k.split('.')[0] in ('learn061','select062','train064','train065','train066'))]+=1
                    if target==20000:
                        kind='shove'
                        if q<.8 and c.effective-c.current>c.pot:counts['deep_low']+=1
                        if sent!=before:counts['new_shove_after_060']+=1
                    elif c.current==20000 and sent=='c':kind='call_allin'
                    if c.cost>=600 and sent!='f' and last is None:
                        last=(batch,s.street,sent[0],-c.paid[seat]-v)
                    if info and info['fold']:counts['model_folds']+=1
                    if target==20000 or (c.current==20000 and c.cost):
                        sample.append([batch,h['hand'],s.street,sent,q,c.cost,v])
                if ver==66:
                    if last:
                        b,st,action,delta=last
                        groups[f'first_cost6bb_{st}_{action}'].append((b,delta))
                    groups[kind].append((batch,v))
                    if kind=='other':
                        size=abs(v)
                        groups['other_'+('small' if size<600 else 'mid' if size<4000 else 'large')].append((batch,v))
                    bot.finish(v/100)
                    verify(dict(bot.checkpoint(),version=66),h['memory'],'memory')
                    verify(bot.review066,h['review066'],'review')
                else:
                    bot.finish(v)
                    verify(bot.table.checkpoint(),h['memory'],'memory')
            print('batch',ver,batch,decisions,net)
        assert n==5000 and net==expected and decisions==(16944 if ver==66 else 21668)
        out[str(ver)]=[n,net,decisions]
assert digest(actor)==frozen[0]
out['counts']=counts
out['risk']=risk
out['groups']={}
for k,rows in groups.items():
    blocks=[sum(v for b,v in rows if b==i) for i in range(25)]
    margin=2.064*statistics.stdev(blocks)*5
    total=sum(blocks)
    out['groups'][k]=[len(rows),total,round(total-margin),round(total+margin)]
print('SUMMARY067'+json.dumps(out))
P('summary067.json').write_text(json.dumps(out,indent=2))
P('jams067.json').write_text(json.dumps(sample))
