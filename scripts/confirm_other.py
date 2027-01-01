"""Only simulation workers on GitHub Actions. Fixed assignment, no optional stopping."""
import os,subprocess,sys,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def worker(i):
    subprocess.run([sys.executable,'-u','scripts/policy_other.py'],env=dict(os.environ,LANE=str(i)),check=True,timeout=860)
with ThreadPoolExecutor(max_workers=4) as executor:
    list(executor.map(worker,range(4)))
rows=[]
for i in range(4):
    rows.extend(csv.DictReader(Path(f'lane-{i}.csv').open()))
match,part=os.environ['MATCH'],int(os.environ['PART'])
assert len(rows)==(30000 if match=='holdem' else 5000)
with open(f'matches-{match}-{part}.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
