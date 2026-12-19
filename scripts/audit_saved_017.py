"""Independent CSV audit of the saved-policy evaluation, no games or training."""
import csv,hashlib,json,math,pathlib,statistics,sys
r=pathlib.Path(sys.argv[1]);report=json.loads((r/'summary.json').read_text())
def read(n):
    with (r/n).open() as f:rows=list(csv.DictReader(f))
    d={(int(x['pair']),int(x['seat'])):x for x in rows}
    assert len(d)==len(rows)==2048
    return d
b=read('before.csv');a=read('after.csv');assert a.keys()==b.keys()
def seed(domain,i):
    return int.from_bytes(hashlib.sha256(f'dolly2-017:{domain}:{i}:0'.encode()).digest()[:4],'big')
train={seed('train-deck',i) for i in range(2048)}
for k in a:
    assert int(a[k]['deck_seed'])==int(b[k]['deck_seed'])==seed('test-deck',k[0])
assert train.isdisjoint(int(x['deck_seed']) for x in a.values())
paired=[sum(float(a[p,s]['net_bb'])-float(b[p,s]['net_bb']) for s in (0,1))*50 for p in range(1024)]
mean=statistics.mean(paired);se=statistics.stdev(paired)/math.sqrt(len(paired));ci=[mean-1.96*se,mean+1.96*se]
assert math.isclose(mean,report['paired_improvement_bb100'])
assert all(math.isclose(x,y) for x,y in zip(ci,report['paired_improvement_ci95']))
for name,data in [('before',b),('after',a)]:
    total=sum(float(x['net_bb']) for x in data.values());assert math.isclose(total,report[name]['net_bb'])
assert report['training_updates_this_run']==0 and report['frozen_test_policy'] and report['restored_actor_identical']
result=dict(independent_pairs=1024,paired_decks_verified=True,train_test_seeds_disjoint=True,
    csv_totals_verified=True,paired_improvement_bb100=mean,paired_improvement_ci95=ci,
    before_full_stack_losses=sum(float(x['net_bb'])==-200 for x in b.values()),
    after_full_stack_losses=sum(float(x['net_bb'])==-200 for x in a.values()),acceptance=False)
(r/'independent_audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
