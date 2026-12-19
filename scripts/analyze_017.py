"""Independently audit archived before/after CSV; does not play or train."""
import csv
import json
import math
import pathlib
import statistics
import sys

root=pathlib.Path(sys.argv[1])
report=json.loads((root/'summary.json').read_text())
def read(name):
    with (root/name).open() as f:return list(csv.DictReader(f))
before,after,training=map(read,('before.csv','after.csv','training-hands.csv'))
def keyed(rows):
    d={(int(r['pair']),int(r['seat'])):r for r in rows}
    assert len(d)==len(rows)
    return d
b,a,t=map(keyed,(before,after,training))
assert a.keys()==b.keys()
assert len(a)==2048 and len(t)==4096
assert {int(r['deck_seed']) for r in training}.isdisjoint(int(r['deck_seed']) for r in before)
deltas={}
for k in a:
    assert a[k]['deck_seed']==b[k]['deck_seed']
    deltas[k]=float(a[k]['net_bb'])-float(b[k]['net_bb'])
paired=[(deltas[p,0]+deltas[p,1])*50 for p in range(1024)]
mean=statistics.mean(paired);se=statistics.stdev(paired)/math.sqrt(len(paired))
interval=[mean-1.96*se,mean+1.96*se]
for key,rows in [('before',before),('after',after)]:
    assert math.isclose(sum(float(r['net_bb']) for r in rows),report[key]['net_bb'])
assert math.isclose(mean,report['paired_improvement_bb100'])
assert all(math.isclose(x,y) for x,y in zip(interval,report['paired_improvement_ci95']))
assert len(report['updates'])==8 and len(report['checkpoints'])==9
assert len({x['model_hash'] for x in report['checkpoints']})==9
assert report['restored_actor_identical'] and report['frozen_test_policy']
result=dict(csv_totals_match=True,paired_decks_match=True,training_decks_disjoint=True,
            eight_distinct_policy_updates=True,paired_improvement_bb100=mean,
            paired_improvement_ci95=interval,acceptance=False,
            before_full_stack_losses=sum(float(r['net_bb'])==-200 for r in before),
            after_full_stack_losses=sum(float(r['net_bb'])==-200 for r in after),
            before_positive_hands=sum(float(r['net_bb'])>0 for r in before),
            after_positive_hands=sum(float(r['net_bb'])>0 for r in after))
(root/'independent_audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
