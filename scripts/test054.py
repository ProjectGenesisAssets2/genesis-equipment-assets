from learn054 import *
from learn043 import game,load_agent,hashlib
path=P('reference/artifacts/deployment/holdem-ppo.pt').resolve()
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
game.bot=load_agent(str(path))

policy=json.loads(P('research/dolly2-054/policy054.json').read_text())
class Defense(Player):
    def __init__(self,name):
        super().__init__(name)
        self.flops=self.leads=0
    def begin(self):
        super().begin()
        self.tag=None
    def act(self,s):
        before=self.seen
        m=super().act(s)
        if before or not self.seen:return m
        if s.street==1 and len(s.history)==3 and s.history[1]['kind']!='raise_to':
            self.flops+=1
            self.leads+=int(s.history[2]['kind']=='raise_to')
        if self.context is None or self.flops<10:return m
        if self.leads/self.flops<.15:
            if m.kind=='call' and int(self.context.split('.')[1]) in policy['fold_bands']:
                self.tag='fold'
                return Action('fold')
        elif self.context in policy['active']:
            self.tag='defend'
            return action(s,policy['active'][self.context])
        return m

if __name__=='__main__':
    j=int(os.environ['SHARD'])
    rows=[]
    for t,rate in [(2,.07),(2,.32),(2,.65),(3,None),(6,None)]:
        name=f'pair054-{j}-{t}-{rate}'
        a=Base(name,river)
        b=Defense(name)
        same=True
        for h in range(500):
            i=5800000+j*500+h
            initial=HoldemState.new(1702600000+i,spec)
            row=[i,t,rate]
            for bot in (a,b):
                s=initial.clone()
                bot.begin()
                if rate is None:v=play(s,bot,i,t,1)[0]
                else:
                    s.apply_action(bot.act(s))
                    opening(s,i,t,rate)
                    v=finish(s,bot,i,t)
                bot.finish(v)
                row.append(v)
            if b.tag:same=False
            if same:assert row[3]==row[4]
            rows.append(row+[b.tag,b.context])
    P('test054.json').write_text(json.dumps(rows))
