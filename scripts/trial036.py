"""Anonymous external evaluation of randomised turn alternatives on 034. No retries."""
from learn026 import actor,digest,frozen,encode_action,post_json,ENDPOINTS,P,json,time
from session034 import Session as Base
from poker_lab.game import Action
from learn026 import seed

class Session(Base):
    def begin(self):
        super().begin()
        self.arm036=None
    def act(self,s):
        m=super().act(s)
        if self.features is not None and self.arm036 is None and not self.skip and s.street==2 and self.changed:
            assert m.kind=='raise_to'
            self.arm036=seed('random-turn036',self.session_id,self.index)%2
            if not self.arm036:return Action('call')
        return m
from poker_lab.slumbot_benchmark import _validate_response,_statistics
from poker_lab.slumbot import state_from_response
from urllib.error import HTTPError
import os
batch=int(os.environ['BATCH'])
session=f'turn036-{batch}'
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
    bot=Session(session)
    count=0
    for i,h in enumerate(hands):
        assert h['hand']==i
        bot.begin()
        for d in h['decisions']:
            s=state_from_response(d['view'])
            assert encode(s,bot.act(s))==d["sent"] and bot.changed==d["changed"] and bot.skip==d["turn_check"]
            count+=1
        assert bot.arm036==h['random_turn']
        assert (bot.key,bot.arm)==(h['key'],h['arm'])
        bot.finish(h['winnings_chips']/100)
        assert bot.checkpoint()==h['memory']
    return count

bot=Session(session)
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
                hands.append(dict(hand=i,random_turn=bot.arm036,decisions=decisions,client_pos=r['client_pos'],winnings_chips=r['winnings'],
                    action=r['action'],key=bot.key,arm=arm,memory=bot.checkpoint()))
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
