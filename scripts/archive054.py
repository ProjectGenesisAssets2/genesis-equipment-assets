from fit054 import bands,bucket,glob,json,Path,policy,st
results=[]
for f in sorted(glob.glob('live053-*/hands.json')):
 d=json.load(open(f));n=r=flops=leads=0;edits=[];unknown=0
 for h in d['hands']:
  a=h['action']
  if h['client_pos']!=1 or not a.startswith('c'):continue
  frequent=(r+4)/(n+10)>=.5
  n+=1
  if a.startswith('ck/'):
   flops+=1
   leads+=a.startswith('ck/b')
   continue
  assert a.startswith('cb300')
  r+=1
  if flops<10:continue
  k=bucket(h['decisions'][0]['view']['hole_cards'])
  if leads/flops<.15:
   if k in policy['fold_bands'] and a.startswith('cb300c'):edits.append(h['winnings_chips'])
  elif frequent and a.startswith('cb300f') and f'2.{k}.fold' in policy['active']:unknown+=1
 results.append(dict(batch=d['batch'],observed=edits,unobserved_calls=unknown))
x=sum([r['observed'] for r in results],[])
delta=[sum(-100-v for v in r['observed']) for r in results]
out=dict(records=results,additional_folds=len(x),net_original=sum(x),net_fold=-100*len(x),gain=sum(delta),by_session=delta,
 avoided=sum(max(-100-v,0) for v in x),forgone=sum(max(100+v,0) for v in x),wins=sum(v>0 for v in x),ties=x.count(0),losses=sum(v<0 for v in x),extra_calls_unpriced=sum(r['unobserved_calls'] for r in results))
print(out)
Path('archive054.json').write_text(json.dumps(out,indent=2))
