from learn026 import *
from poker_lab.slumbot_benchmark import _validate_response,_statistics
model=json.loads(P('research/dolly2-026/policy.json').read_text())
def play(s,u):
    return policy(s,u,model,None)[0]
for i in range(12):
    small,large=[HoldemState.new(i,x) for x in (spec,SLUMBOT_SPEC)]
    j=0
    while not small.is_terminal():
        u=seed('check',i,j)
        a=play(small,u)
        b=play(large,u)
        assert a.kind==b.kind and (a.amount or 0)*50==(b.amount or 0)
        small.apply_action(a);large.apply_action(b);j+=1
    assert large.is_terminal()
print('Scale checks passed')
hands=[]
token=None
def request(kind,payload):
    time.sleep(.30)
    try:return post_json(ENDPOINTS[kind],payload)
    except HTTPError as e:
        print(kind,'HTTP',e.code);raise
    except URLError as e:
        print(kind,type(e.reason).__name__,getattr(e.reason,'errno',None));raise
try:
    for i in range(200):
        version=26 if ((i%4>=2) ^ bool(seed('block',i//4)%2)) else 23
        mode=None
        decisions=[]
        r=request('new_hand' ,{'token':token} if token else {})
        prev=sent=street=None
        for j in range(32):
            s=_validate_response(r,prev,sent,street)
            token=r.get('token',token)
            assert token
            if r.get('winnings') is not None:
                hands.append(dict(hand=i,version=version,decisions=decisions,client_pos=r['client_pos'],winnings_chips=r['winnings'],action=r['action']))
                print(i,r['client_pos'],r['winnings'])
                break
            a,mode,k=policy(s,seed('live027',i,j),model if version==26 else {},mode)
            decisions.append(dict(street=s.street,key=k,mode=mode,pot=sum(s._contributions),kind=a.kind,amount=a.amount,hole=r['hole_cards'],board=r['board']))
            sent=encode_action(a,facing_bet=s._contributions[s.current_player()]<max(s._contributions))
            prev,street=r,s.street
            r=request('act',{'token':token,'incr':sent})
        else:raise ValueError('Action limit')
finally:
    for v in (23,26):print(v,_statistics([h for h in hands if h["version"]==v]))
    pathlib.Path('live027.json').write_text(json.dumps(dict(hands=hands,stats=_statistics(hands))))
assert len(hands)==200 and digest(actor)==frozen[0]
