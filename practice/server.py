"""Fernandito · mesa privada de práctica. Una sesión en memoria."""
import json, random, sys
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
import pyspiel,eval7
if (Path(__file__).parent/"scripts").is_dir():sys.path.insert(0,str(Path(__file__).parent/"scripts"))
from dolly040 import Table
from dolly2_math_core import CARDS,CARD_NAMES,showdown_payouts

class Practice:
    def __init__(self,n,rng=None):
        if type(n)!=int or not 2<=n<=10: raise ValueError
        self.n=n
        self.rng=rng or random.SystemRandom()
        self.hand=0
        self.game=pyspiel.load_game('universal_poker',dict(numPlayers=n,betting='nolimit',
            stack=' '.join(['400']*n),blind='2 1' if n==2 else ' '.join(map(str,[1,2]+[0]*(n-2))),
            numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',numSuits=4,numRanks=13,
            numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa'))
        self.bots=[None]+[Table(n,'Dolly-'+str(i)) for i in range(1,n)]
        self.total=0
        self.start()

    def start(self):
        if self.hand and not self.s.is_terminal():raise ValueError
        self.hero=(self.n-1-self.hand)%self.n
        self.hand+=1
        self.folded=set()
        self.log=[]
        self.s=self.game.new_initial_state()
        for i,bot in enumerate(self.bots[1:],1):bot.begin((self.hero+i)%self.n,[400]*self.n,2)
        self.advance()

    def view(self,p):
        x=self.s.observation_tensor(p)
        n=self.n
        return tuple(i for i,v in enumerate(x[n:n+52]) if v),tuple(i for i,v in enumerate(x[n+52:n+104]) if v),list(map(int,x[n+104:]))

    def name(self,p):
        return 'Vos' if p==self.hero else 'Dolly '+str((p-self.hero)%self.n)+' · IA'

    def move(self,a):
        p=self.s.current_player()
        if type(a)!=int or a not in self.s.legal_actions():raise ValueError
        _,b,c=self.view(p)
        if a==0:self.folded.add(p)
        self.s.apply_action(a)
        diff=self.view(p)[2][p]-c[p]
        verb=['Retiro','Iguala' if diff else 'Pasa','Pozo','All-in'][a]
        self.log.append([len(b),self.name(p),verb, diff])

    def advance(self):
        while not self.s.is_terminal():
            if self.s.is_chance_node():
                self.s.apply_action(self.rng.choice(self.s.legal_actions()))
                continue
            p=self.s.current_player()
            if p==self.hero:return
            h,b,c=self.view(p)
            self.move(self.bots[(p-self.hero)%self.n].decide(h,b,self.folded,c,self.s.legal_actions()))
        _,b,c=self.view(self.hero)
        ranks=[eval7.evaluate([CARDS[i] for i in self.view(p)[0]+b]) if len(b)==5 else 0 for p in range(self.n)]
        order=[1,0] if self.n==2 else list(range(self.n))
        # Equal starting stacks: folded chips belong to the same contested pot.
        # Refund the unique unmatched excess before rounding a split once.
        exact=showdown_payouts(c,[p in self.folded for p in range(self.n)],ranks)
        if any(abs(v-cost-w)>1e-6 for v,cost,w in zip(exact,c,self.s.returns())):
            raise RuntimeError('Showdown')
        awards=[0]*self.n
        awards[c.index(max(c))]=max(c)-sorted(c)[-2]
        live=[p for p in order if p not in self.folded]
        best=max(ranks[p] for p in live)
        winners=[p for p in live if ranks[p]==best]
        share,odd=divmod(sum(c)-sum(awards),len(winners))
        for j,p in enumerate(winners):awards[p]+=share+int(j<odd)
        self.net=[v-cost for v,cost in zip(awards,c)]
        if sum(self.net) or any(abs(v-w)>=1 for v,w in zip(self.net,self.s.returns())):raise RuntimeError('Premios',c,self.folded,self.net,self.s.returns())
        for i,bot in enumerate(self.bots[1:],1):bot.finish(self.net[(self.hero+i)%self.n])
        self.total+=self.net[self.hero]

    def act(self,a):
        if self.s.is_terminal() or self.s.current_player()!=self.hero:raise ValueError
        self.move(a)
        self.advance()

    def public(self):
        end=self.s.is_terminal()
        _,board,c=self.view(self.hero)
        show=end and self.n-len(self.folded)>1
        seats=[]
        for i in range(self.n):
            p=(self.hero+i)%self.n
            cards=self.view(p)[0] if i==0 or (show and p not in self.folded) else []
            pos=('BB','D / SB')[p] if self.n==2 else ('SB' if p==0 else 'BB' if p==1 else 'D' if p==self.n-1 else '')
            seats.append(dict(name=self.name(p),pos=pos,fold=p in self.folded,paid=c[p],
                cards=[CARD_NAMES[k] for k in cards],net=self.net[p] if end else None))
        legal={}
        if not end:
            for a in self.s.legal_actions():
                prev=self.s
                try:
                    self.s=prev.child(a)
                    legal[a]=self.view(self.hero)[2][self.hero]-c[self.hero]
                finally:self.s=prev
        return dict(hand=self.hand,total=self.total,board=[CARD_NAMES[k] for k in board],pot=sum(c),seats=seats,legal=legal,end=end,log=self.log)

class Handler(BaseHTTPRequestHandler):
    def reply(self,body,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path=='/':return self.reply(Path(__file__).with_name('mesa.html').read_bytes(),'text/html')
        if self.path=='/state':return self.state()
        self.send_error(404)

    def state(self):
        d=self.server.table.public()
        d['rev']=self.server.rev
        self.reply(json.dumps(d).encode(),'application/json')

    def do_POST(self):
        if self.path!='/play' or self.headers.get('Content-Type')!='application/json' or self.headers.get('Origin')!='http://127.0.0.1:'+str(self.server.server_port):
            return self.send_error(403)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<=512:raise ValueError
            req=json.loads(self.rfile.read(size))
            if req['rev']!=self.server.rev:raise ValueError
            t=self.server.table
            if req['op']=='start':self.server.table=Practice(req['n'])
            elif req['op']=='next':t.start()
            elif req['op']=='act':t.act(req['a'])
            else:raise ValueError
        except (ValueError,KeyError,TypeError):return self.send_error(409)
        self.server.rev+=1
        self.state()

if __name__=='__main__':
    server=HTTPServer(('127.0.0.1',8765),Handler)
    server.table=Practice(3)
    server.rev=0
    print('http://127.0.0.1:8765',flush=True)
    server.serve_forever()
