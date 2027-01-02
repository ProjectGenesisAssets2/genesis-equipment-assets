"""Count historical opportunities before fitting the pressure policy."""
from flop_accounting import *
import gzip,base64
from acpc_features import cards

def rows():
    for name in ['g5','confirmation']:
        a=json.loads(Path('research/dolly-flop/'+name+'.csv.gz.json').read_text())
        d=gzip.decompress(base64.b64decode(a['data']))
        assert hashlib.sha256(d).hexdigest()==a['sha256']
        for r in csv.DictReader(io.StringIO(d.decode())):
            if r['arm']=='calibrated':yield 'g5',r
    for opp in ('holdem','final'):
        for part in range(10):
            with (root/f'matches-{opp}-{part}.csv').open() as f:
                for r in csv.DictReader(f):
                    if r['arm']=='calibrated':yield opp,r

def samples(opp,r):
    validate_line(r)
    seat=int(r['seat'])
    seed=int(r['deal'])
    assert fp(seed)==r['digest']
    deck=np.random.default_rng(seed).permutation(52).tolist()
    h=tuple(sorted(deck[seat*2:seat*2+2]))
    paid=[100,50]
    for st,line in enumerate(r['line'].split('/')):
        moves=re.findall('r[0-9]+|c|f',line)
        for i,m in enumerate(moves):
            p=(int(st==0)+i)%2
            high=max(paid)
            if st and p==seat and high<20000:
                need=high-paid[p]
                context='check' if not need and i else 'lead' if not need else 'reraise' if i>=2 else 'face'
                b=tuple(sorted(deck[4:6+st]))
                e=cards(h,b)[5]
                size=(int(m[1:])-high)/(2*high) if m[0]=='r' else 0.
                reply=moves[i+1][0] if i+1<len(moves) else '-'
                yield dict(opp=opp,deal=seed,seat=p,st=st,context=context,e=e,action=m[0],
                           size=size,reply=reply,pot=sum(paid)/100,need=need/100,paid=paid[p]/100,
                           gain=(cents(r)+paid[p])/sum(paid),net=cents(r)/100,pre=r['pre'])
            if m=='c':paid[p]=high
            elif m.startswith('r'):paid[p]=int(m[1:])

if __name__=='__main__':
    hands=list(rows())
    assert Counter(o for o,r in hands)==dict(g5=10000,final=10000,holdem=10000)
    data=[z for o,r in hands for z in samples(o,r)]
    emit('decisions.csv',encode(data))
    for opp in ('g5','final','holdem'):
        out={}
        for k in ('lead','check','face'):
            for st in (1,2,3):
                pool=[x for x in data if x['opp']==opp and x['context']==k and x['st']==st]
                out[k+str(st)]=[len(pool)]
                for a,b in [(0,.5),(.5,.8),(.8,1.2),(1.2,300)]:
                    rr=[x for x in pool if x['action']=='r' and a<=x['size']<b]
                    out[k+str(st)].append([len(rr),sum(x['reply']=='f' for x in rr),sum(x['reply']=='r' for x in rr)])
        save(opp,out)
