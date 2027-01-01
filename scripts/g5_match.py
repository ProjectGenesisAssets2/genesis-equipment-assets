"""Independent paired sessions. Only ACPC-visible cards cross the pipe."""
import csv,hashlib,os,subprocess,sys,time,random
from pathlib import Path
from poker_lab.game import HoldemState,GameSpec,Action
from final_fullgame_adapter import Candidate
from dolly2_math_core import CARD_NAMES
from dolly21 import Robust21,Dolly21
from dolly_ev import Downside

def message(s,seat,i):
    board=s.deck[4:s._dealt]
    shown=s.is_terminal() and s.history[-1]['kind']!='fold'
    def fmt(cards):return ''.join(CARD_NAMES[c] for c in cards)
    hole='|'.join(fmt(s.deck[p*2:p*2+2]) if p==seat or shown else '' for p in (0,1))
    board=''.join('/'+fmt(group) for group in [board[:3],board[3:4],board[4:]] if group)
    paid=[100,50]
    streets=['']*(s.street+1)
    for e in s.history:
        p=e['player']
        paid[p]+=e['paid']
        streets[e['street']]+= ('r'+str(paid[p])) if e['kind']=='raise_to' else e['kind'][0]
    assert paid==s._contributions
    return f"MATCHSTATE:{seat}:{i}:{'/'.join(streets)}:{hole}{board}"

class G5:
    def __init__(self,seed):
        self.translated=0
        self.p=subprocess.Popen(['dotnet','G5.Acpc.dll'],cwd='g5out',env=dict(os.environ,G5_SEED=str(seed)),
             stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    def exchange(self,line):
        print(line,file=self.p.stdin,flush=True)
        while True:
            reply=self.p.stdout.readline()
            if not reply:raise RuntimeError(('G5 quit',self.p.poll(),line))
            if reply.startswith(('ACK ','TOTAL ')):return reply.rstrip().split(' ',1)
            raise RuntimeError(('G5 stdout',reply,line))
    def update(self,s,seat,i):
        line=message(s,seat,i)
        k,token=self.exchange(line)
        assert k=='ACK' and (token!='-')==(not s.is_terminal() and s.current_player()==seat),(line,token)
        if token=='-':return
        if token=='f':return Action('fold')
        if token=='c':return Action('call')
        assert token.startswith('r') and token[1:].isdigit()
        amount=int(token[1:])
        # G5 ACPC serializes ActionType.AllIn as r<stack> even facing an all-in.
        # A matching commitment with no possible raise is a call.
        if amount==max(s._contributions)==s.spec.stack:
            assert s._contributions[seat]<amount and s._legal()==(True,True,None,None)
            self.translated+=1
            return Action('call')
        return Action('raise_to',amount-s._street_start[seat])
    def close(self,expected):
        k,n=self.exchange('END')
        assert k=='TOTAL' and int(n)==expected,(k,n,expected)
        assert self.p.wait(timeout=10)==0

def player(arm):
    c=Candidate('final','matched')
    if arm in ('blend','calibrated'):
        from dolly_policy import Policy
        c.bot=Policy(2,'matched',mode=arm)
    elif arm=='robust':c.bot=Robust21(2,'matched')
    elif arm=='d21':c.bot=Dolly21(2,'matched')
    elif arm=='downside':c.bot=Downside(2,'matched')
    elif arm=='acpc':
        from dolly_acpc import Academic
        c.bot=Academic(2,'matched')
    else:assert arm=='final'
    return c

def session(arm,block,side,count,start):
    spec=GameSpec()
    assert (spec.stack,spec.big_blind,spec.small_blind)==(20000,100,50)
    a=player(arm)
    a.bot.acpc_seed=(508830000 if arm in ("blend","calibrated") else 8830000)+block*2+side
    rival=G5((54200100 if arm in ('blend','calibrated') else 4200100)+block*2+side)
    total=0
    rows=[]
    for i in range(count):
        deal=start+block*100+i
        s=HoldemState.new(deal,spec)
        p=(i+side)%2
        before=rival.translated
        a.start(p,spec)
        while True:
            action=rival.update(s,1-p,i)
            if s.is_terminal():break
            if s.current_player()==p:action=a.act(s)
            assert action is not None and len(s.history)<256
            try:s.apply_action(action)
            except Exception:
                print(arm,deal,p,message(s,1-p,i),action,s._legal(),flush=True)
                raise
        net=s.returns()
        assert sum(net)==0 and abs(net[p])<=20000
        total+=net[1-p]
        if isinstance(a.bot,Dolly21):a.bot.observe_public(a.public_events(s))
        a.finish(net[p],events=s.history)
        pre=message(s,1-p,i).split(':')[3].split('/')[0]
        extra=dict(edited=int(a.bot.edited),trials=a.bot.trials,raises=a.bot.raises,weight=a.bot.weight) if arm in ('blend','calibrated') else {}
        rows.append(dict(**extra,arm=arm,block=block,side=side,seat=p,deal=deal,
            digest=hashlib.sha256(bytes(s.deck)).hexdigest(),bb=net[p]/100,pre=pre,
            decisions=sum(e['player']==p for e in s.history),translated=rival.translated-before,
            supervised=len(getattr(a.bot,'elicited',[]))))
    rival.close(total)
    return rows

def run():
    t=time.monotonic()
    rows=[]
    count=int(os.getenv('COUNT','20'))
    for block in range(int(os.getenv('BLOCK','0')),int(os.getenv('BLOCK','0'))+int(os.getenv('N_BLOCKS','1'))):
        for side in (0,1):
            for arm in os.getenv('ARMS','robust').split(','):
                rows+=session(arm,block,side,count,int(os.getenv('FIRST','6100000000')))
                print(arm,block,side,len(rows),time.monotonic()-t,flush=True)
    with open('matches.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
if __name__=='__main__':run()
