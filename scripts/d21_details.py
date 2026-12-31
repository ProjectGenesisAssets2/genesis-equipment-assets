"""Descriptive paired decompositions. After a change, opponents can respond differently."""
import csv,io,json
from collections import defaultdict,Counter
from zipfile import ZipFile
from pathlib import Path
from d21_verify import read,ci
import numpy as np


def paired(tag,agent):
    report={}
    for mode in ('holdem','duel'):
        items=defaultdict(dict)
        for j in range(10):
            for r in csv.DictReader(io.StringIO(read(mode+'-'+str(j)+'.csv',tag).decode())):
                if r['arm'] not in (agent,'downside'):continue
                items[r['deal'],r['seat']][r['arm']]=r
        assert len(items)==10000
        side=defaultdict(list)
        transitions=defaultdict(list)
        for (deal,seat),entry in items.items():
            a,b=entry[agent],entry['downside']
            assert a['deck']==b['deck']
            delta=float(a['bb'])-float(b['bb'])
            if int(a['intervene']):
                if a['after']=='3':cause='to_jam'
                elif a['before']=='0' and a['after']=='1':cause='fold_to_call'
                elif a['before']=='3':cause='from_jam'
                else:cause='other'
            else:cause='no_new_action'
            transitions[cause].append(delta)
            side[seat].append(delta)
        assert all(len(x)==5000 for x in side.values())
        report[mode]=dict(positions={s:ci([np.array(seq).reshape(50,100).sum(axis=1)])
                                     for s,seq in side.items()},
                          breakdown={k:dict(n=len(v),delta_bb=sum(v),
                            bb100_contribution=sum(v)/100) for k,v in transitions.items()})
    return report


def configs(tag,agent):
    raw=json.loads(ZipFile(tag+'results.zip').read('results.json'))
    data=[]
    for j in range(36):
        k=raw[str(j)]
        d=k['downside'][agent+'_minus_arm']
        data.append(dict(regime=['stable','changing','unseen','pressure'][j//9],
                n=2+j%9,agent=agent,hands=k[agent]['hands'],bb100=k[agent]['bb100'][0],
                downside=k['downside']['bb100'][0],delta=d[0],low=d[1],high=d[2],
                stacks=k[agent]['stacks'],downside_stacks=k['downside']['stacks'],
                changes=k[agent]['corrections']))
    return data


if __name__=='__main__':
    tables=[]
    for tag,agent in [('d21-','d21'),('rb-','robust')]:
        Path(agent+'-hu.json').write_text(json.dumps(paired(tag,agent),indent=2))
        tables.extend(configs(tag,agent))
    with open('configs.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(tables[0]))
        w.writeheader()
        w.writerows(tables)
