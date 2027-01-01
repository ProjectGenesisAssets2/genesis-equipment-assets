"""Paired G5 trial. Same frozen ACPC bridge for both arms."""
from g5_match import G5,player,message,GameSpec,HoldemState,hashlib,Dolly21
from dolly22 import Dolly22,response

def session(arm,block,side,count,start):
    spec=GameSpec()
    assert (spec.stack,spec.big_blind,spec.small_blind)==(20000,100,50)
    a=player('calibrated')
    if arm=='d22':a.bot=Dolly22(2,'matched')
    a.bot.acpc_seed=608830000+block*2+side
    rival=G5(64200100+block*2+side)
    total=0
    rows=[]
    for i in range(count):
        deal=start+block*count+i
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
        events=a.public_events(s)
        a.bot.observe_public(events)
        a.finish(net[p],events=s.history)
        pre=message(s,1-p,i).split(':')[3].split('/')[0]
        extra=dict(edited=int(a.bot.edited),trials=a.bot.trials,raises=a.bot.raises,weight=a.bot.weight)
        k,n=getattr(a.bot,'sample',(0,0))
        extra.update(line=message(s,1-p,i).split(':')[3],attack=int(getattr(a.bot,'attack',0)),
                     eligible=int(getattr(a.bot,'eligible',0)),prior_folds=k,prior_n=n,
                     response=response(events,100) if p==1 else None)
        rows.append(dict(**extra,arm=arm,block=block,side=side,seat=p,deal=deal,
            digest=hashlib.sha256(bytes(s.deck)).hexdigest(),bb=net[p]/100,pre=pre,
            decisions=sum(e['player']==p for e in s.history),translated=rival.translated-before,
            supervised=len(getattr(a.bot,'elicited',[]))))
    rival.close(total)
    return rows
