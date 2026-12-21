"""Assemble a clean candidate from a strict allowlist. Keep the third-party engine external."""
from pathlib import Path
import hashlib,shutil,json
out=Path('Dolly041')
out.mkdir()
files=['scripts/'+s+'.py' for s in ('dolly035','multi035','session034','session032','session030','session028',
    'selector030','selector029','adapt028','learn026','dolly2_math_core','dolly2_fullgame_bridge',
    'dolly2_risk019','dolly2_risk023','table035_game','check035','variable038','variable040','check040','dolly040','dolly041','check041','bridge041')]
files+=['research/dolly2-017/evaluation-inputs/actor-8.npz','research/dolly2-026/policy.json',
    'research/dolly2-029/profiles.json','research/dolly2-030/profiles.json',
    'research/dolly2-032/policy.json','research/dolly2-034/policy.json']
files+=['research/dolly2-035/table-%d.json'%n for n in range(3,11)]
files+=['research/dolly2-035/README.md']
files+=['research/dolly2-040/rules-%d.json'%n for n in range(2,11)]+['research/dolly2-040/README.md']
files+=["research/dolly2-041/README.md"]
for f in files:
    dest=out/f
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(f,dest)
shutil.copyfile('research/dolly2-041/README.md',out/'README.md')
(out/'sha256.json').write_text(json.dumps({f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in files},indent=2))
