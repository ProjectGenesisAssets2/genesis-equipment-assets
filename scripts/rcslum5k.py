"""Anonymous external evaluation of Dolly RC040. No retries."""
from learn026 import actor,digest,frozen,encode_action,post_json,ENDPOINTS,P,json,time
from learn061 import RC,menu,action_for_slot,np
from learn026 import SLUMBOT_SPEC
assert SLUMBOT_SPEC.stack==20000 and SLUMBOT_SPEC.big_blind==100
class Candidate(RC):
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
batch=int(os.environ['BATCH'])
session=f'slumbot040-bench5k-{batch}'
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
    bot=Candidate()
    count=0
    for i,h in enumerate(hands):
        assert h['hand']==i
        bot.begin(h['client_pos'])
        for d in h['decisions']:
            s=state_from_response(d['view'])
            assert encode(s,bot.act(s))==d["sent"]
            count+=1
        bot.finish(h['winnings_chips'])
        verify(bot.table.checkpoint(),h['memory'],'memory')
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
        decisions=[]
        r=request('new_hand',{'token':token} if token else {})
        bot.begin(r['client_pos'])
        prev=sent=street=None
        for j in range(32):
            s=_validate_response(r,prev,sent,street)
            token=r.get('token',token)
            assert token
            if r.get('winnings') is not None:
                bot.finish(r['winnings'])
                hands.append(dict(hand=i,decisions=decisions,client_pos=r['client_pos'],winnings_chips=r['winnings'],
                    action=r['action'],memory=bot.table.checkpoint(),review066=None))
                P('hands.json').write_text(json.dumps(dict(batch=batch,target=N,hands=hands,interruptions=prior.get('interruptions',[])+breaks)))
                print(i,r['client_pos'],r['winnings'])
                break
            sent=encode(s,bot.act(s))
            view={k:r[k] for k in ('client_pos','hole_cards','board','action')}
            decisions.append(dict(view=view,sent=sent))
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
