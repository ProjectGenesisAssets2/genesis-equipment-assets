"""Paired descriptive analysis of already finished 008, no model training."""
import csv,json,pathlib
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]/'evidence'
arrays={};summaries=[];reference=None
for kind in ['baseline','equity']:
    for replica in range(3):
        folder=ROOT/'artifacts'/f'dolly2-008-{kind}-{replica}'
        with (folder/'hands.csv').open() as f: rows=list(csv.DictReader(f))
        rows.sort(key=lambda x:(int(x['pair']),int(x['seat'])))
        keys=[(int(x['pair']),int(x['seat']),int(x['deck_seed'])) for x in rows]
        if reference is None:reference=keys
        assert keys==reference and len(keys)==len(set(keys))==4096
        arrays[kind,replica]=np.array([float(x['net_bb']) for x in rows]).reshape(-1,2)
        report=json.loads((folder/'summary.json').read_text())
        assert arrays[kind,replica].sum()==report['net_bb']
        summaries.append(report)
delta=np.stack([(arrays['equity',r]-arrays['baseline',r]).mean(axis=1)*100 for r in range(3)])
rng=np.random.default_rng(880081);draws=[]
for _ in range(5000):
    seeds=rng.integers(0,3,size=3);deals=rng.integers(0,2048,size=2048)
    draws.append(float(delta[np.ix_(seeds,deals)].mean()))
result=dict(independent_shared_deals=2048,training_replicas=3,hands_per_run=4096,
    per_seed_delta_bb100=delta.mean(axis=1).tolist(),mean_delta_bb100=float(delta.mean()),
    crossed_bootstrap_ci95_bb100=np.quantile(draws,[.025,.975]).tolist(),
    net_bb_by_kind={kind:sum(float(arrays[kind,r].sum()) for r in range(3)) for kind in ['baseline','equity']},
    caveat='Exploratory crossed bootstrap over deals and only three training seeds. The same deals are shared across all six runs. No P02 acceptance evidence.')
(ROOT/'analysis008.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
