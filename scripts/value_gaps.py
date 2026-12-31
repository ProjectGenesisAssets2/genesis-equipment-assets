"""Break down verified trajectories without predicting unobserved payoffs."""
import csv, re, json
from collections import defaultdict
from zipfile import ZipFile
import io
from scipy.stats import t
import numpy as np

def bins():
    return defaultdict(lambda:defaultdict(list))
report={}
for name,file in [('reference','base.zip'),('ev','ev.zip'),('downside','down.zip')]:
    z=ZipFile(file)
    table=bins()
    sessions=set()
    for row in csv.DictReader(io.TextIOWrapper(z.open(next(f for f in z.namelist() if f.endswith('hands.csv'))))):
        seat=int(row['seat'])
        if seat!=1:continue
        s=int(row['session'])
        sessions.add(s)
        net=float(row['net_bb'])
        seq=row['action'].split('/')
        opening=re.findall(r'b\d+|[ckf]',seq[0])
        if opening[0]!='c': continue
        result='raised' if opening[1][0]=='b' else 'checked'
        table['limps'][s].append(net)
        table[result][s].append(net)
        if result=='raised':
            decision=opening[2][0]
            table['raised_then_'+decision][s].append(net)
        if seq[-1].endswith('f'):
            moves=re.findall(r'b\d+|[ckf]',seq[-1])
            actor=int(len(seq)==1) ^ ((len(moves)-1)%2)
            key=('dolly_folds_' if actor==seat else 'rival_folds_')+str(len(seq)-1)
        else:key='showdown'
        table[key][s].append(net)
    summary={}
    for key,g in table.items():
        vals=[v for session in g.values() for v in session]
        vsfold=np.array([sum(x+.5 for x in g[s]) for s in sorted(sessions)])
        half=t.ppf(.975,len(vsfold)-1)*vsfold.std(ddof=1)/np.sqrt(len(vsfold))
        summary[key]=dict(n=len(vals),net=sum(vals),component_vs_fold=[vsfold.mean(),vsfold.mean()-half,vsfold.mean()+half])
    for keys in (['raised','checked'], [k for k in summary if 'folds_' in k or k=='showdown']):
        assert sum(summary[k]['net'] for k in keys)==summary['limps']['net']
    report[name]=summary
print(json.dumps(report,indent=2))