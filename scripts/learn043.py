from learn032 import finish,collect,stats,game,P,json,sys,os,hashlib,load_agent,HoldemState,spec,adversary,np,copy
from session043 import Base,Session,context,Action,menu,action_for_slot
from dolly040 import Table
import collections

def train(j):
    out=[]
    for t in (0,1,2,3,4):
        a=Base(f'learn043-{j}-{t}')
        for h in range(600):
            i=2400000+j*3000+t*600+h
            seat=h%2
            s=HoldemState.new(1702600000+i,spec)
            a.begin();step=0;obs=[]
            while not s.is_terminal():
                if s.current_player()==seat:
                    move=a.act(s)
                    row=context(s,move)
                    if row:
                        k,x,alt,pot=row
                        shadow=s.clone()
                        while not shadow.is_terminal():shadow.apply_action(Action('call'))
                        y=(int(np.sign(shadow.returns()[seat]))+1)/2
                        fork=s.clone();fork.apply_action(alt)
                        twin=copy.copy(a);twin.responses=a.responses.copy()
                        w,_=finish(fork,twin,i,seat,t,step)
                        obs.append([k,x,y,w,pot])
                    s.apply_action(move)
                else:adversary(s,i,step,t);step+=1
            v=s.returns()[seat]/2
            assert sum(s.returns())==0
            for k,x,y,w,pot in obs:out.append([i,k,x,y,(w-v)/pot])
            a.finish(v)
    return out

def fit():
    blocks=collect('train')
    # Isolate calibration from policy selection by shard.
    x=np.array([r[2] for b in blocks[:6] for r in b]);y=np.array([r[3] for b in blocks[:6] for r in b])
    w=np.linalg.solve(x.T@x+3*np.eye(x.shape[1]),x.T@y)
    samples=collections.defaultdict(list);err=[]
    for b in blocks[6:]:
        for i,k,z,label,gain in b:
            q=z[1];pred=float(np.clip(w@z,0,1))
            err.append([(label-q)**2,(label-pred)**2])
            samples[k+'.'+str(int(pred<q-.1))].append(gain)
    rules={};info={}
    for k,l in sorted(samples.items()):
        if len(l)<60:continue
        m=np.mean(l);se=np.std(l,ddof=1)/np.sqrt(len(l))
        info[k]=[len(l),m,se]
        if m>2*se and m>.01:rules[k]=len(l)
    print(len(x),len(err),np.mean(err,0),rules)
    P('policy.json').write_text(json.dumps(dict(w=w.tolist(),rules=rules)))
    P('training.json').write_text(json.dumps(dict(fit=len(x),selection=len(err),mse=np.mean(err,0).tolist(),groups=info)))

class Integrated:
    changed=False
    def __init__(self):self.table=Table(2,'control040')
    def act(self,s):
        p=s.current_player()
        raw=np.asarray(s.raw.information_state_tensor())
        h=list(map(int,np.flatnonzero(raw[2:54])))
        b=list(map(int,np.flatnonzero(raw[54:106])))
        slot=self.table.decide(h,b,set(),list(map(int,s._contributions)),list(menu(s)))
        return action_for_slot(s,slot)

def test(j):
    model=json.loads(P('policy.json').read_text())
    out=[]
    for t in (1,2,3,4,0):
        name=f'eval043-{t}-{j}'
        bots=[Base(name),Session(name,model,43),Session(name,model,44)]
        fixed=Integrated()
        for h in range(500):
            i=2600000+j*2500+t*500+h
            s=HoldemState.new(1702600000+i,spec)
            row=[i,t]
            for a in bots:
                a.begin()
                v,_=finish(s.clone(),a,i,h%2,t,0)
                a.finish(v);row.append(v)
            fixed.table.begin(h%2,[400,400],2)
            v,_=finish(s,fixed,i,h%2,t,0)
            fixed.table.finish(2*v)
            out.append(row+[v,bots[1].edits,bots[2].edits])
    return out

def report():
    blocks=collect('test')
    x=np.array(blocks);assert x.shape==(16,2500,8)
    out={}
    for t in range(6):
        y=x if t==5 else np.array([z[z[:,1]==t] for z in x])
        v=y[:,:,2:6]
        out[t]=dict(net=v.sum((0,1)).tolist(),edits=y[:,:,6:].sum((0,1)).tolist(),
          delta={str(a)+'-'+str(b):stats((v[:,:,a]-v[:,:,b]).mean(1)*100) for a in [1,2] for b in (0,3)})
    print(out)
    P('summary.json').write_text(json.dumps(out))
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
