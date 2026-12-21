from learn032 import finish,collect,stats,game,P,json,sys,os,hashlib,load_agent,HoldemState,spec,adversary,np,copy
from session034 import Session as Base
from session037 import Session
def test(j):
    out=[]
    weights=None
    for tag in (1,2,3,4,0):
        name=f'test037-{tag}-{j}'
        a=Base(name);b=Session(name)
        for h in range(1000):
            i=1100000+5000*j+1000*tag+h
            a.begin();b.begin()
            s=HoldemState.new(1702600000+i,spec)
            v,_=finish(s.clone(),a,i,h%2,tag,0)
            w,_=finish(s,b,i,h%2,tag,0)
            a.finish(v);b.finish(w)
            out.append([i,tag,v,w,int(b.skip),int(b.features is not None)])
            if h%250==249:b=Session(name,json.loads(json.dumps(b.checkpoint())))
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
        rows=test(int(os.environ['SHARD']))
        P('rows.json').write_text(json.dumps(rows))
