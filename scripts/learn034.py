from learn032 import finish,collect,stats,game,P,json,sys,os,hashlib,load_agent,HoldemState,spec,adversary,np,copy
from session034 import Session,Base,Action

def train(j):
    out=[]
    for t in (1,2,3,4):
        a=Session(f'fit034-{t}-{j}',weights=[])
        for h in range(625):
            i=800000+j*2500+(t-1)*625+h
            s=HoldemState.new(1702600000+i,spec)
            seat=h%2
            a.begin();step=0;alt=None
            while not s.is_terminal():
                if s.current_player()==seat:
                    move=a.act(s)
                    if a.features is not None and alt is None:
                        branch=s.clone()
                        branch.apply_action(Action('call'))
                        twin=copy.copy(a);twin.responses=a.responses.copy()
                        alt,_=finish(branch,twin,i,seat,t,step)
                    s.apply_action(move)
                else:
                    adversary(s,i,step,t);step+=1
            v=s.returns()[seat]/2
            if alt is not None:out.append([i,a.features,(v-alt)/a.size])
            a.finish(v)
    return out

def fit():
    obs=[r for block in collect('train') for r in block]
    assert len({r[0] for r in obs})==len(obs)>1000
    x=np.array([r[1] for r in obs]);y=np.array([r[2] for r in obs])
    # Ridge regularization. Bound the training influence of rare full stacks only.
    w=np.linalg.solve(x.T@x+20*np.eye(x.shape[1]),x.T@np.clip(y,-4,4))
    assert np.isfinite(w).all()
    info=dict(n=len(y),predicted_checks=int((x@w<0).sum()),mean_unclipped=float(y.mean()))
    print(info)
    P('policy.json').write_text(json.dumps(w.tolist()))
    P('training.json').write_text(json.dumps(info))

def test(j):
    out=[]
    weights=json.loads(P('policy.json').read_text())
    for tag in (1,2,3,4,0):
        name=f'test034-{tag}-{j}'
        a=Base(name);b=Session(name,weights=weights)
        for h in range(1000):
            i=900000+5000*j+1000*tag+h
            a.begin();b.begin()
            s=HoldemState.new(1702600000+i,spec)
            v,_=finish(s.clone(),a,i,h%2,tag,0)
            w,_=finish(s,b,i,h%2,tag,0)
            a.finish(v);b.finish(w)
            out.append([i,tag,v,w,int(b.skip),int(b.features is not None)])
            if h%250==249:b=Session(name,json.loads(json.dumps(b.checkpoint())),weights)
    return out

def report():
    blocks=collect('test');out={}
    for t in range(5):
        v=np.array([[r[2:] for r in b if r[1]==t] for b in blocks])
        assert v.shape==(16,1000,4)
        d=(v[:,:,1]-v[:,:,0]).sum(1)
        out[t]=dict(net=v[:,:,:2].sum((0,1)).tolist(),busts=(v[:,:,:2]==-200).sum((0,1)).tolist(),
            choices=v[:,:,2:].sum((0,1)).tolist(),delta_ci=stats(d/10),better=int((d>0).sum()))
    print(out)
    P('summary.json').write_text(json.dumps(out,indent=2))
    P('all.json').write_text(json.dumps(blocks))

if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='fit':fit()
    elif stage=='report':report()
    else:
        path=P('reference/artifacts/deployment/holdem-ppo.pt').resolve()
        assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
        game.bot=load_agent(str(path))
        rows=(train if stage=='train' else test)(int(os.environ['SHARD']))
        P('rows.json').write_text(json.dumps(rows))
