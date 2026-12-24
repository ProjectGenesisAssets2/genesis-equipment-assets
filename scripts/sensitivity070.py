import json,statistics as st,collections
from pathlib import Path
by=collections.defaultdict(list)
for j in range(40):
    for k,i,v in json.loads(Path(f'stress070-{j}/stress070.json').read_text()):
        by[k].append(v)
print('SENS070'+json.dumps({k:[len(v),st.mean(v),sum(x>0 for x in v)] for k,v in by.items()}))
