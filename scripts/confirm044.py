"""Anonymous external evaluation of Dolly 044. No retries."""
from learn026 import actor,digest,frozen,encode_action,post_json,ENDPOINTS,P,json,time
from session043 import Session
model=json.loads(P("research/dolly2-043/policy.json").read_text())
from poker_lab.slumbot_benchmark import _validate_response,_statistics
from poker_lab.slumbot import state_from_response
from urllib.error import HTTPError
import os
batch=int(os.environ['BATCH'])
session=f'slumbot044-confirm-{batch}'
N=200
time.sleep(2*batch)
def request(kind,payload):
    time.sleep(.50)
    try:return post_json(ENDPOINTS[kind],payload)
    except HTTPError as e:
        print(kind,'HTTP',e.code);raise

def encode(s,a):
    return encode_action(a,facing_bet=s._contributions[s.current_player()]<max(s._contributions))

def replay(hands):
    bot=Session(session,model,44)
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
        assert dict(bot.checkpoint(),version=44)==h['memory'] and bot.edits==h['edits'] and bot.scores==h['scores']
    return count

bot=Session(session,model,44)
hands=[];token=None
start=time.monotonic()
try:
    for i in range(N):
        if time.monotonic()-start>990:break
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
                    action=r['action'],key=bot.key,arm=arm,memory=dict(bot.checkpoint(),version=44),edits=bot.edits,scores=bot.scores))
                print(i,r['client_pos'],r['winnings'])
                break
            sent=encode(s,bot.act(s))
            view={k:r[k] for k in ('client_pos','hole_cards','board','action')}
            decisions.append(dict(view=view,sent=sent,changed=bot.changed,turn_check=bot.skip))
            prev,street=r,s.street
            r=request('act',{'token':token,'incr':sent})
        else:raise ValueError('Action limit')
finally:
    out=dict(batch=batch,hands=hands,stats=_statistics(hands),target=N)
    P('hands.json').write_text(json.dumps(out))
    print(out['stats'])
out['verified_decisions']=replay(hands)
assert digest(actor)==frozen[0]
P('hands.json').write_text(json.dumps(out))
print('Verified decisions',out['verified_decisions'])
assert len(hands)==N
