from pathlib import Path
import json, math, statistics, subprocess, sys
root=Path(sys.argv[1])
def load(prefix,n,count):
    folder=root/f'{prefix}-{n}'
    rows=json.loads((folder/'pairs.json').read_text())
    summary=json.loads((folder/'summary.json').read_text())
    assert len(rows)==count and summary['players']==n and summary['restored']
    for col,name in enumerate(('control','learned')):
        assert math.isclose(math.fsum(x[col] for x in rows),summary[name],abs_tol=1e-7)
    memory=json.loads(subprocess.check_output(['openssl','cms','-decrypt','-binary','-inform','DER','-in',str(folder/'memory.cms'),'-inkey',sys.argv[2]]))
    assert sum(x[-2] for x in memory)==summary['decisions']
    assert all(x[0]==n and 1<=x[1]<n and x[-3] in x[-4] for x in memory)
    return rows
def stats(v):
    m=statistics.mean(v)
    e=1.96*statistics.stdev(v)/math.sqrt(len(v))
    return [round(x,3) for x in (m,m-e,m+e)]
report=[]
for n in range(2,11):
    a=load('table',n,1000)
    b=load('relative',n,5000)
    assert all(x[0]==y[0] for x,y in zip(a,b))
    row=dict(players=n,matched_delta_vs020=stats([y[1]-x[1] for x,y in zip(a,b)]),
             fresh_net=stats([y for x,y in b[1000:]]),
             fresh_delta_vs_call=stats([y-x for x,y in b[1000:]]))
    report.append(row)
    print(row)
(root/'tables_audit.json').write_text(json.dumps(report,indent=2))
