from session032 import Original,Session,alternatives
from learn026 import P,json,sys,os,hashlib,load_agent,HoldemState,spec,adversary,np
import learn026 as game
from adapt028 import stats
import copy,collections

def finish(s,agent,i,seat,style,j,record=False):
    edits=0; forks=[]
    while not s.is_terminal():
        if s.current_player()==seat:
            move=agent.act(s)
            edits+=int(getattr(agent,'changed',False))
            if record:
                k,opts=alternatives(s,move)
                for name,action in opts.items():
                    alt=s.clone()
                    alt.apply_action(action)
                    v,_=finish(alt,copy.copy(agent),i,seat,style,j)
                    forks.append((k,name,v))
            s.apply_action(move)
        else:
            adversary(s,i,j,style);j+=1
    assert sum(s.returns())==0
    v=s.returns()[seat]/2
    if record:return v,[(k,name,w-v) for k,name,w in forks]
    return v,edits

def simulate(j,stage):
    out=[]
    if stage=='train':
        a=Original('train032-'+str(j))
        for h in range(2000):
            i=600000+j*2000+h
            a.begin()
            v,examples=finish(HoldemState.new(1702600000+i,spec),a,i,h%2,(0,1,2,4)[(h//125)%4],0,True)
            a.finish(v)
            out.append([i,examples])
    else:
        path=P('reference/artifacts/deployment/holdem-ppo.pt').resolve()
        assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
        game.bot=load_agent(str(path))
        table=json.loads(P('policy.json').read_text())
        for tag in (3,4,2,1):
            name=f'test032-{tag}-{j}'
            a=Original(name);b=Session(name,table=table)
            for h in range(1000):
                i=700000+4000*j+1000*(tag-1)+h
                a.begin();b.begin()
                s=HoldemState.new(1702600000+i,spec)
                v,_=finish(s.clone(),a,i,h%2,tag,0)
                w,n=finish(s,b,i,h%2,tag,0)
                a.finish(v);b.finish(w)
                out.append([i,tag,v,w,n])
                if h%250==249:b=Session(name,json.loads(json.dumps(b.checkpoint())),table)
    P('rows.json').write_text(json.dumps(out))
    print(stage,j,len(out))

def collect(stage):
    return [json.loads(P(f'data/{stage}-{j}/rows.json').read_text()) for j in range(16)]
def fit():
    data=collections.defaultdict(dict)
    for block in collect('train'):
        for i,examples in block:
            for k,name,d in examples:
                draws=data[k,name]
                draws[i]=draws.get(i,0)+d
    rules={};report={};scores={}
    for (k,name),draws in sorted(data.items()):
        x=np.array(list(draws.values()))
        if len(x)<2:continue
        m=x.mean();se=x.std(ddof=1)/np.sqrt(len(x))
        lower=m-2*se
        report[k+'_'+name]=[len(x),m,se]
        if len(x)>=120 and lower>scores.get(k,0):
            rules[k]=name;scores[k]=lower
    print('rules',rules)
    P('policy.json').write_text(json.dumps(rules,indent=2))
    P('training.json').write_text(json.dumps(report,indent=2))
def report():
    blocks=collect('test')
    out={}
    for tag in (3,4,2,1):
        v=np.array([[r[2:] for r in g if r[1]==tag] for g in blocks])
        assert v.shape==(16,1000,3)
        delta=(v[:,:,1]-v[:,:,0]).sum(1)
        out[tag]=dict(net=v[:,:,:2].sum((0,1)).tolist(),busts=(v[:,:,:2]==-200).sum((0,1)).tolist(),
          edits=int(v[:,:,2].sum()),delta_ci=stats(delta/10),better=int((delta>0).sum()))
    print(out)
    P('summary.json').write_text(json.dumps(out,indent=2))
    P('all.json').write_text(json.dumps(blocks))
if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='fit':fit()
    elif stage=='report':report()
    else:simulate(int(os.environ['SHARD']),stage)
