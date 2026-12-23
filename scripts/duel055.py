"""Academic heads-up duel, frozen RC040 vs 055 and 054 control.
Matched deals, both seats, separate sessions; integer chips, no cash value.
"""
import json, os, sys, statistics as st, math
from pathlib import Path
RULES={'1.0.2.1.0':'overbet','1.0.3.1.0':'overbet','2.0.0.1.0':'third','2.0.2.1.0':'overbet','3.0.0.1.0':'third','3.0.2.1.0':'overbet','3.0.3.1.0':'jam'}

def duel(j):
    from learn055_sizing import Sizing, Defense, HoldemState, spec, Action
    from learn043 import Integrated
    from learn026 import menu, action_for_slot, np
    class RC(Integrated):
        def act(self,s):
            raw=np.asarray(s.raw.information_state_tensor())
            h=list(map(int,np.flatnonzero(raw[2:54])))
            b=list(map(int,np.flatnonzero(raw[54:106])))
            legal=list(menu(s));same=2 in legal and menu(s)[2]==spec.stack
            if same:legal[legal.index(2)]=3
            a=self.table.decide(h,b,set(),list(map(int,s._contributions)),legal)
            return action_for_slot(s,2 if same and a==3 else a)
    rows=[]
    for seat in (0,1):
        name=f'duel055-{j}-{seat}'
        agents=[Defense(name),Sizing(name,RULES)]
        controls=[RC(),RC()]
        for h in range(500):
            i=6600000+500*j+h
            initial=HoldemState.new(1702600000+i,spec)
            row=[i,seat]
            for a,b in zip(agents,controls):
                s=initial.clone();a.begin()
                b.table.begin(1-seat,[spec.stack]*2,spec.big_blind)
                counts=[[0,0,0],[0,0,0]]
                while not s.is_terminal():
                    p=s.current_player()
                    m=(a if p==seat else b).act(s)
                    c=s._contributions
                    cost=max(c)-c[p];pot=sum(c)+cost
                    if m.kind=='raise_to':
                        target=m.amount+s._street_start[p]
                        _,_,lo,hi=s._legal()
                        assert lo<=target<=hi
                        z=counts[int(p!=seat)]
                        z[0]+=1;z[1]+=int(target==hi);z[2]+=int(target-max(c)>4*pot)
                    s.apply_action(m)
                assert sum(s.returns())==0
                v=s.returns()[seat]/spec.big_blind
                a.finish(v);b.table.finish(-v*spec.big_blind)
                row.extend([v,counts])
            row.append(agents[1].edits);rows.append(row)
    Path('duel055.json').write_text(json.dumps(rows))
    print('duel',j,len(rows),flush=True)

def report():
    blocks=[json.loads(Path(f'duel055-{j}/duel055.json').read_text()) for j in range(16)]
    assert all(len(b)==1000 for b in blocks)
    rows=sum(blocks,[])
    assert len({(r[0],r[1]) for r in rows})==16000
    out={}
    for label,ix in [('054',2),('055',4)]:
        rates=[100*st.mean(r[ix] for r in b) for b in blocks]
        m=st.mean(rates);e=2.131*st.stdev(rates)/4
        out[label]=dict(hands=len(rows),net_bb=sum(r[ix] for r in rows),bb100=m,ci95=[m-e,m+e],won=sum(r[ix]>0 for r in rows),lost=sum(r[ix]<0 for r in rows),tied=sum(r[ix]==0 for r in rows),seat_bb100=[100*st.mean(r[ix] for r in rows if r[1]==s) for s in (0,1)],raises_jams_over4pot=[[sum(r[ix+1][p][k] for r in rows) for k in range(3)] for p in (0,1)])
    d=[100*st.mean(r[4]-r[2] for r in b) for b in blocks]
    m=st.mean(d);e=2.131*st.stdev(d)/4
    out['paired_delta']=dict(bb100=m,ci95=[m-e,m+e],edits=sum(r[6] for r in rows))
    Path('report_duel055.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2))
if __name__=='__main__':
    if sys.argv[1]=='report':report()
    else:duel(int(os.environ['SHARD']))
