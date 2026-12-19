"""Descriptive loss attribution from the existing P02 pilot; no new games."""
import csv,json,pathlib,collections,math
root=pathlib.Path(__file__).resolve().parents[1]/'evidence'
folder=root/'artifacts/dolly2-010-p02-pilot'
with (folder/'hands.csv').open() as f:hands=list(csv.DictReader(f))
with (folder/'decisions.csv').open() as f:decisions=list(csv.DictReader(f))
byhand=collections.defaultdict(list)
for d in decisions:byhand[int(d['pair']),int(d['seat'])].append(d)
groups=collections.defaultdict(list);allin=[];stages=collections.defaultdict(list)
for h in hands:
    key=int(h['pair']),int(h['seat']);v=float(h['net_bb']);ds=byhand[key]
    last=ds[-1] if ds else None
    slot=int(last['slot']) if last else None
    facing=last is not None and last['allin_facing']=='True'
    category=('call_facing_allin' if facing and slot==1 else 'fold_facing_allin' if facing and slot==0 else {0:'other_fold',1:'other_call',2:'last_pot_raise',3:'last_allin_raise',None:'no_decision'}[slot])
    groups[category].append(v)
    if facing and slot==1:
        allin.append(dict(pair=key[0],seat=key[1],increment_vs_fold_bb=v+float(last['own'])/2,net_bb=v,street=int(last['street'])))
    if last:stages[int(last['street'])].append(v)
def stats(v):
    return dict(hands=len(v),net_bb=sum(v),gross_gains_bb=sum(max(x,0) for x in v),gross_losses_bb=sum(max(-x,0) for x in v),full_stack_losses=sum(x==-200 for x in v))
def cluster_ci(rows):
    per=collections.defaultdict(float)
    for r in rows:per[r['pair']]+=r['increment_vs_fold_bb']
    x=[per[p]/2*100 for p in range(1024)];mu=sum(x)/len(x)
    sd=math.sqrt(sum((v-mu)**2 for v in x)/(len(x)-1));se=sd/math.sqrt(len(x))
    return [mu-1.96*se,mu+1.96*se]
assert sum(sum(v) for v in groups.values())==-11882
faced=[d for d in decisions if d['allin_facing']=='True']
report=dict(hands=len(hands),decisions=len(decisions),by_final_own_action={k:stats(v) for k,v in groups.items()},
    by_final_decision_street={k:stats(v) for k,v in stages.items()},
    facing_allin=dict(decisions=len(faced),choices=dict(collections.Counter(d['slot'] for d in faced)),mean_fold_probability=(sum(float(d['fold_probability']) for d in faced)/len(faced) if faced else None)),
    realized_call_increment_vs_fold=dict(hands=len(allin),sum_bb=sum(r['increment_vs_fold_bb'] for r in allin),ci95_bb100_across_all_paired_deals=cluster_ci(allin)),
    limitations='Groups describe the final own action, not causal attribution of all earlier losses. Call-minus-fold uses observed returns for those selected calls; it is not an estimate of the correct decision for every unobserved hand or a justification for folding all all-ins. No cards/equity or alternative raise values were logged.')
(root/'analysis010.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
