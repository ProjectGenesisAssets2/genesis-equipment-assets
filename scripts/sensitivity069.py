import json,statistics as st,collections
from pathlib import Path
groups=collections.defaultdict(list)
counts=collections.Counter()
tot=0
for j in range(20):
    for i,g,street,scores in json.loads(Path(f'stress069-{j}/stress069.json').read_text()):
        counts[g]+=1
        tot+=64*len(scores)
        for k,v in scores.items():
            if k!='base':groups[g+'_'+k].append(v-scores['base'])
print('STRESS069'+json.dumps(dict(states=counts,rollouts=tot,results={k:[len(a),st.mean(a),sum(x>0 for x in a)] for k,a in groups.items()})))