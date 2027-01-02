"""No-limit Hold'em, practice tables. All chip units are integers (100 per BB)."""
import secrets,random,eval7
from supported_policy import Supported
from dolly2_math_core import CARDS,CARD_NAMES
from variable038 import settle

BB=100
STACK=200*BB
STAGES={0:'Preflop',3:'Flop',4:'Turn',5:'River'}
HANDS=['Carta alta','Par','Doble par','Trío','Escalera','Color','Full','Póker','Escalera de color']

def fmt(v):return f'{v/BB:g}'.replace('.',',')
def name(p):return 'Vos' if p==0 else ('Dolly' if p==1 else f'Dolly {p}')
def labels(cards):return [CARD_NAMES[c] for c in cards]

class Mesa:
    def __init__(self,n=2,seed=None):
        if type(n)!=int or not 2<=n<=10:raise ValueError('Mesa inválida')
        self.n=n
        self.rng=random.Random(seed) if seed is not None else secrets.SystemRandom()
        self.bots={i:Supported(n,'matched') for i in range(1,n)}
        for i,a in self.bots.items():a.acpc_seed=secrets.randbits(63) if seed is None else 500000+seed+i
        self.total=[0]*n
        self.records=[]
        self.done=True
        self.deal()

    def deal(self):
        if not self.done:raise ValueError('Mano en curso')
        n=self.n
        self.num=len(self.records)+1
        self.btn=(self.num-1)%n
        self.order=[(self.btn+1+i)%n for i in range(n)]
        self.sb=int(n==2)
        self.bb=1-self.sb
        self.actor=(self.bb+1)%n
        self.pending=set(range(n))
        self.folded=set()
        self.paid=[0]*n
        self.paid[self.sb]=50
        self.paid[self.bb]=100
        self.opening=0
        self.inc=BB
        self.deck=list(range(52))
        self.rng.shuffle(self.deck)
        self.board=[]
        self.events=[]
        self.log=[]
        self.done=False
        self.reveal=False
        self.outcome=''
        self.net=[0]*n
        self.winners=[]
        for uid,bot in self.bots.items():
            ids=['D' if x==uid else 'P'+str(x) for x in self.order]
            bot.start(ids,[STACK]*n,BB)
        for p in [self.sb,self.bb]:self.log.append([0,self.order[p],'Ciega',self.paid[p]])

    def hole(self,p):
        return self.deck[p*2:p*2+2]

    def menu(self):
        if self.done:return {}
        high=max(self.paid)
        due=high-self.paid[self.actor]
        return dict(call=due,minimum=min(high+self.inc,STACK) if high<STACK else None,
                    maximum=STACK,high=high,opening=self.opening)

    def history(self,a):
        return [(a.ids[i],s,k) for i,s,k,*_ in self.events]

    def ai(self):
        if self.done or not self.order[self.actor]:raise ValueError('No es turno de Dolly')
        p=self.actor
        bot=self.bots[self.order[p]]
        menu=self.menu()
        targets={1:None}
        if menu['call']:targets[0]=None
        low=menu['minimum']
        if low is not None:
            pot=sum(self.paid)+2*max(self.paid)-self.paid[p]
            if low<=pot<STACK:targets[2]=pot
            targets[3]=STACK
        h=tuple(sorted(self.hole(p)))
        board=tuple(sorted(self.board))
        move,target=bot.reviewed(h,board,set(self.folded),self.paid[:],targets,self.history(bot),
                                  low,public_events=self.events[:])
        if move>=2:
            if target is None:target=targets[move]
            self.act('raise',int(target))
        else:self.act(['fold','call'][move])

    def act(self,action,amount=None):
        if self.done:raise ValueError('Mano terminada')
        player=self.actor
        high=max(self.paid)
        old=self.paid[player]
        pot=sum(self.paid)
        menu=self.menu()
        if action=='fold' and menu['call']:
            move=0;word='Se retira'
            self.folded.add(player)
        elif action=='call':
            move=1;word='Iguala' if menu['call'] else 'Pasa'
            self.paid[player]=high
        elif action=='raise' and type(amount)==int and menu['minimum'] and menu['minimum']<=amount<=STACK:
            move=3 if amount==STACK else 2
            word='All-in' if move==3 else ('Apuesta' if high==self.opening else 'Sube a')
            self.inc=max(self.inc,amount-high)
            self.paid[player]=amount
            self.pending=set(range(self.n))-self.folded
        else:raise ValueError('Acción o monto fuera del menú legal')
        self.pending.remove(player)
        st=len(self.board)
        self.events.append((player,st,move,self.paid[player]-old,pot,max(self.paid)-high))
        self.log.append([st,self.order[player],word,self.paid[player]-self.opening if move>=2 else self.paid[player]-old])
        if len(self.folded)==self.n-1:return self.finish()
        if not self.pending:
            live=set(range(self.n))-self.folded
            assert len({self.paid[x] for x in live})==1
            if max(self.paid)==STACK or st==5:
                self.board=self.deck[2*self.n:2*self.n+5]
                return self.finish()
            self.board=self.deck[2*self.n:2*self.n+(3 if not st else st+1)]
            self.opening=max(self.paid)
            self.inc=BB
            self.pending=live
            player=-1
        self.actor=next((player+i)%self.n for i in range(1,self.n+1) if (player+i)%self.n in self.pending)

    def finish(self):
        self.done=True
        live=set(range(self.n))-self.folded
        self.reveal=len(live)>1
        ranks=[0]*self.n
        if self.reveal:
            assert len(self.board)==5
            for p in live:ranks[p]=eval7.evaluate([CARDS[x] for x in self.hole(p)+self.board])
        win=max(ranks[p] for p in live)
        self.winners=[self.order[p] for p in sorted(live) if ranks[p]==win]
        payout=settle(self.paid,self.folded,ranks,list(range(self.n)))
        for p,uid in enumerate(self.order):
            self.net[uid]=payout[p]-self.paid[p]
            self.total[uid]+=self.net[uid]
            if uid:
                a=self.bots[uid]
                a.observe_public(self.events)
                a.end(self.net[uid],self.history(a))
        assert sum(self.net)==sum(self.total)==0
        self.outcome=HANDS[win>>24] if self.reveal else 'Por retiro'
        self.records.append(dict(mano=self.num,jugadores=self.n,boton=self.btn,cartas=labels(self.hole(self.order.index(0))),
            mesa=labels(self.board),acciones=self.log,resultado=self.outcome,ganadores=self.winners,
            neto_bb=self.net[0]/BB,acumulado_bb=self.total[0]/BB,pozo_bb=sum(self.paid)/BB))

    def view(self):
        players=[]
        for p,uid in enumerate(self.order):
            visible=uid==0 or self.reveal and p not in self.folded
            players.append(dict(id=uid,name=name(uid),cards=labels(self.hole(p)) if visible else [],
                stack=STACK-self.paid[p]+(self.paid[p]+self.net[uid] if self.done else 0),
                bet=self.paid[p]-self.opening,folded=p in self.folded,net=self.net[uid],
                role='BTN · SB' if self.n==2 and p==1 else 'BB' if p==self.bb else 'SB' if p==self.sb else 'BTN' if uid==self.btn else ''))
        return dict(players=sorted(players,key=lambda v:v['id']),board=labels(self.board),hand=self.num,
            street=STAGES[len(self.board)],done=self.done,outcome=self.outcome,winners=self.winners,
            actor=None if self.done else self.order[self.actor],pot=sum(self.paid),total=self.total[0],
            menu=self.menu() if not self.done and self.order[self.actor]==0 else {},log=self.log,
            hands=len(self.records),wins=sum(r['neto_bb']>0 for r in self.records))
