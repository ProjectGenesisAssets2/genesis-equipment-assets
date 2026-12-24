"""Independent stress test. Synthetic limpers with concealed strength or passive calls."""
from train071 import *
params=json.loads(Path('research/dolly2-071/policy071.json').read_text())['params']
j=int(os.environ['SHARD'])
rows=[]
def limper(s,i,step,t):
    c=context(s)
    if not s.street and c.hero==1:
        q=strength(s,192)
        u=seed('071-test',i,step)/2**32
        if not s.history:
            if q<.34 and u<.60:return s.apply_action(Action('fold'))
            if (t=='trap' and .47<q<.63 and u<.55) or (t=='loose' and q>.72):
                return s.apply_action(Action('raise_to',6))
            return s.apply_action(Action('call'))
        if len(s.history)==2 and s.history[0]['kind']=='call' and c.cost:
            if t=='trap' and c.low is not None and (q>.61 or u<.19):
                return s.apply_action(Action('raise_to',min(c.high,max(c.low,c.current*3))))
            if q<(.42 if t=='trap' else .33) and u<.65:return s.apply_action(Action('fold'))
            return s.apply_action(Action('call'))
    return oppose(s,i,step,13 if t=='trap' else 6)

import train071
train071.oppose=limper
for z,kind in enumerate(('trap','loose','rotate')):
    name=f'stress071-{j}-{z}'
    agents=[agent071(name,p) for p in ('066','070',params)]+[Plan070(name,post)]
    for h in range(1000):
        i=43000000+3000*j+1000*z+h
        t=kind if z<2 else ('trap' if (h//200+j)%2 else 'loose')
        s=HoldemState.new(1702600000+i,spec)
        vals=[play071(a,s,i,t,(h+j)%2) for a in agents]
        rows.append([i,t,kind,h,(h+j)%2,[x[0] for x in vals],int(vals[2][1]),int(bool(vals[2][2] and vals[2][2][0].startswith('0.'))),int(vals[2][3])])
Path('stress071.json').write_text(json.dumps(rows))
