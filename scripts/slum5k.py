"""Anonymous external evaluation of Dolly 066. No retries."""
from learn026 import actor,digest,frozen,encode_action,post_json,ENDPOINTS,P,json,time
from train066 import RangeBot as Candidate
rules=json.loads(P("research/dolly2-066/policy066.json").read_text())
assert len(rules['weights'])==16
from poker_lab.slumbot_benchmark import _validate_response,_statistics
from poker_lab.slumbot import state_from_response
from urllib.error import HTTPError
import os
batch=int(os.environ['BATCH'])
session=f'slumbot066-bench5k-{batch}'
N=200
time.sleep(3*(batch%5))
def request(kind,payload):
    if time.monotonic()-start>950:raise TimeoutError()
    time.sleep(.50)
    try:return post_json(ENDPOINTS[kind],payload,timeout=60)
    except HTTPError as e:
        print(kind,'HTTP',e.code);raise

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
def replay(hands):
    bot=Candidate(session,rules)
    count=0
    for i,h in enumerate(hands):
        assert h['hand']==i
        bot.begin()
        for d in h['decisions']:
            s=state_from_response(d['view'])
            assert encode(s,bot.act(s))==d["sent"] and bot.changed==d["changed"] and bot.skip==d["turn_check"]
            count+=1
        assert (bot.key,bot.arm)==(h['key'],h['arm'])
        bot.finish(h['winnings_chips']/100)
        verify(dict(bot.checkpoint(),version=66),h['memory'],'memory')
        verify(bot.scores,h['scores'],'scores')
        assert bot.edits==h['edits'] and bot.openEdit==h['opening'] and bot.defEdit==h['defense'] and bot.edit==h['river053'] and bot.change==h['rule061'] and bot.press060==h['value060'] and bot.active==h['active062'] and bot.edit062==h['lead062'] and bot.edit064==h['turn064'] and bot.tag==h['sb054'] and bot.edit065==h['value065']
        verify(bot.review066,h['review066'],'review066')
    return count,bot

prior=json.loads(P('prior/hands.json').read_text()) if P('prior/hands.json').exists() else dict(batch=batch,target=N,hands=[])
assert prior['batch']==batch and prior['target']==N
hands=prior['hands']
offset=len(hands)
assert 0<=offset<=N
_,bot=replay(hands)
token=None
start=time.monotonic()
breaks=[]
while len(hands)<N:
    i=len(hands)
    try:
        if time.monotonic()-start>920:break
        bot.begin()
        decisions=[]
        r=request('new_hand',{'token':token} if token else {})
        prev=sent=street=None
        for j in range(32):
            s=_validate_response(r,prev,sent,street)
            token=r.get('token',token)
            assert token
            if r.get('winnings') is not None:
                arm=bot.arm
                bot.finish(r['winnings']/100)
                hands.append(dict(hand=i,decisions=decisions,client_pos=r['client_pos'],winnings_chips=r['winnings'],
                    action=r['action'],key=bot.key,arm=arm,memory=dict(bot.checkpoint(),version=66),edits=bot.edits,scores=bot.scores,opening=bot.openEdit,defense=bot.defEdit,river053=bot.edit,rule061=bot.change,value060=bot.press060,sb054=bot.tag,active062=bot.active,lead062=bot.edit062,turn064=bot.edit064,value065=bot.edit065,review066=bot.review066))
                P('hands.json').write_text(json.dumps(dict(batch=batch,target=N,hands=hands,interruptions=prior.get('interruptions',[])+breaks)))
                print(i,r['client_pos'],r['winnings'])
                break
            sent=encode(s,bot.act(s))
            view={k:r[k] for k in ('client_pos','hole_cards','board','action')}
            decisions.append(dict(view=view,sent=sent,changed=bot.changed,turn_check=bot.skip))
            prev,street=r,s.street
            r=request('act',{'token':token,'incr':sent})
        else:raise ValueError('Action limit')
    except (TimeoutError,ConnectionError,HTTPError) as exc:
        if isinstance(exc,HTTPError) and exc.code not in (502,503,504):raise
        breaks.append((i,type(exc).__name__))
        if len(breaks)>=4:break
        time.sleep(15*len(breaks))
        _,bot=replay(hands)
        token=None
out=dict(batch=batch,hands=hands,stats=_statistics(hands),target=N,interruptions=prior.get("interruptions",[])+breaks)
P('hands.json').write_text(json.dumps(out))
out['verified_decisions']=replay(hands)[0]
out['resumed_after']=offset
assert digest(actor)==frozen[0]
P('hands.json').write_text(json.dumps(out))
print('Verified decisions',out['verified_decisions'])
print("Completed",len(hands))
