"""Anonymous free-play Slumbot evaluation, no login or wagering."""
import os,time,json
from pathlib import Path
from poker_lab.slumbot import ENDPOINTS,SLUMBOT_SPEC,encode_action,state_from_response
from poker_lab.slumbot_benchmark import post_json,_validate_response
from ev_bridge import make as Candidate
v=os.environ.get('EV_OBJECTIVE','ev')
assert v in ('ev','downside')
batch=int(os.environ['BATCH'])
assert 0<=batch<100
name='slumbot-ev-'+str(batch)
a=Candidate(v,name)
rows=[]
token=None
started=time.monotonic()
def request(k,payload):
    if time.monotonic()-started>900:raise TimeoutError('Session time limit')
    time.sleep(1.0)
    return post_json(ENDPOINTS[k],payload,timeout=30)
try:
    for i in range(100):
        r=request('new_hand',{'token':token} if token else {})
        p=r['client_pos'];a.start(p,SLUMBOT_SPEC)
        prev=sent=street=None
        ds=[]
        for _ in range(40):
            s=_validate_response(r,prev,sent,street)
            token=r.get('token',token)
            assert token and p==r['client_pos']
            if r.get('winnings') is not None:
                net=r['winnings'];assert abs(net)<=SLUMBOT_SPEC.stack
                a.finish(net,protocol=r['action'])
                rows.append(dict(hand=i,seat=p,bb=net/SLUMBOT_SPEC.big_blind,action=r['action'],decisions=ds,risk=list(a.bot.risk)))
                Path('slumbot-ev.json').write_text(json.dumps(dict(version=v,batch=batch,hands=rows,verified=False)))
                if len(rows)%25==0:print('completed',len(rows),'netBB',sum(x['bb'] for x in rows),flush=True)
                break
            m=a.act(s)
            sent=encode_action(m,facing_bet=s._contributions[p]<max(s._contributions))
            ds.append(dict(view={k:r[k] for k in ('client_pos','hole_cards','board','action')},sent=sent))
            prev,street=r,s.street
            r=request('act',{'token':token,'incr':sent})
        else:raise RuntimeError('action limit')
    assert len(rows)==100
    replay=Candidate(v,name)
    for h in rows:
        replay.start(h['seat'],SLUMBOT_SPEC)
        for d in h['decisions']:
            s=state_from_response(d['view'])
            m=replay.act(s)
            assert encode_action(m,facing_bet=s._contributions[h['seat']]<max(s._contributions))==d['sent']
        replay.finish(h['bb']*SLUMBOT_SPEC.big_blind,protocol=h['action'])
    Path('slumbot-ev.json').write_text(json.dumps(dict(version=v,batch=batch,hands=rows,verified=True)))
    from collections import Counter
    vals=[x['bb'] for x in rows]
    print('SLUM_PRESSURE'+json.dumps(dict(version=v,hands=len(rows),netBB=sum(vals),bb100=100*sum(vals)/len(vals),large_losses=sum(x<=-30 for x in vals),gross_won=sum(max(0,x) for x in vals),gross_lost=sum(min(0,x) for x in vals),risk=dict(Counter(r['reason'] for h in rows for r in h['risk'])))),flush=True)
    print('verified',v,len(rows),'netBB',sum(vals),flush=True)
finally:
    print('final',v,'completed',len(rows),flush=True)
