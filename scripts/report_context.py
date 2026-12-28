import json,math,statistics as st
from pathlib import Path
from collections import Counter
panels=[];allrows=[];risk=Counter()
for i in range(18):
    d=json.loads(Path(f'context-multi-{i}/context-multi.json').read_text())
    s=d['summary'];rows=d['rows'];assert s['seats']==2+i%9 and len(rows)==1000
    assert s['regime']==('stable' if i<9 else 'changing')
    panels.append(s);allrows.extend(rows);risk.update(s['risk'])
def metrics(rows,col):
    x=[r[col] for r in rows]
    return dict(n=len(x),netBB=sum(x),bb100=100*st.mean(x),gross_won=sum(max(0,v) for v in x),gross_lost=sum(min(0,v) for v in x),large_losses=sum(v<=-30 for v in x))
out={}
for k,rows in [('stable',allrows[:9000]),('changing',allrows[9000:]),('all',allrows)]:
    d=[r[1]-r[2] for r in rows]
    blocks=[100*st.mean(d[i:i+100]) for i in range(0,len(d),100)]
    m=st.mean(blocks);hw=1.98*st.stdev(blocks)/math.sqrt(len(blocks))
    out[k]=dict(contextual=metrics(rows,1),previous=metrics(rows,2),reference076=metrics(rows,3),delta_bb100=m,ci95_approx=[m-hw,m+hw])
out['risk']=dict(risk);out['panels']=panels
print('CONTEXT_SUMMARY'+json.dumps({k:v for k,v in out.items() if k!='panels'}))
Path('context-summary.json').write_text(json.dumps(out,indent=2))
