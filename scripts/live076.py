from train071 import *
from learn026 import encode_action,post_json,ENDPOINTS
from poker_lab.slumbot_benchmark import _validate_response
from poker_lab.slumbot import state_from_response
import time,re,sys
from learn061 import menu,action_for_slot,np
params=json.loads(Path('research/dolly2-071/policy071.json').read_text())['params']
class ExternalRC(RC):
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

def make(v,name):
    if v=='040':return ExternalRC()
    return agent071(name,params if v=='071' else '066')
def start(a,p):
    if isinstance(a,ExternalRC):a.begin(p)
    else:a.begin()
def finish(a,p,net,action):
    if isinstance(a,Adapt071):
        seq=re.findall(r'b[0-9]+|[ckf]',action.split('/')[0])
        a.observe071(p,[dict(street=0,kind='raise_to' if x.startswith('b') else 'call' if x=='c' else 'fold' if x=='f' else 'check') for x in seq])
    a.finish(net if isinstance(a,ExternalRC) else net/100)
def choose(a,s):
    return encode_action(a.act(s),facing_bet=s._contributions[s.current_player()]<max(s._contributions))
def play(j):
    v=('071','066','040')[j%3]
    name='final076-'+str(j)
    path=Path('hands.json')
    hands=json.loads(Path('prior/hands.json').read_text())['hands'] if Path('prior/hands.json').exists() else []
    def replay():
        a=make(v,name)
        for i,h in enumerate(hands):
            assert h['hand']==i and h['v']==v and h['j']==j
            p=h['client_pos']
            start(a,p)
            for d in h['decisions']:assert choose(a,state_from_response(d['view']))==d['sent']
            finish(a,p,h['winnings_chips'],h['action'])
        return a
    a=replay()
    token=None
    t=time.monotonic()
    def request(k,payload):
        if time.monotonic()-t>900:raise TimeoutError()
        time.sleep(.55)
        return post_json(ENDPOINTS[k],payload,timeout=45)
    while len(hands)<200:
        r=request('new_hand',{'token':token} if token else {})
        p=r['client_pos']
        start(a,p)
        prev=sent=street=None
        ds=[]
        for _ in range(40):
            s=_validate_response(r,prev,sent,street)
            token=r.get('token',token)
            assert token and p==r['client_pos']
            if r.get('winnings') is not None:
                net=r['winnings']
                finish(a,p,net,r['action'])
                hands.append(dict(hand=len(hands),v=v,j=j,client_pos=p,winnings_chips=net,action=r['action'],decisions=ds))
                path.write_text(json.dumps(dict(batch=j,hands=hands)))
                if len(hands)%25==0:print('completed',len(hands),flush=True)
                break
            sent=choose(a,s)
            ds.append(dict(view={k:r[k] for k in ('client_pos','hole_cards','board','action')},sent=sent))
            prev,street=r,s.street
            r=request('act',{'token':token,'incr':sent})
        else:raise RuntimeError('action limit')
    replay()
    print('verified',v,len(hands))
if __name__=='__main__':play(int(os.environ['BATCH']))
