"""Assemble a clean candidate from a strict allowlist. Keep the third-party engine external."""
from pathlib import Path
import hashlib,shutil,json
out=Path('Dolly044HU')
out.mkdir()
files=['scripts/'+s+'.py' for s in ('hu044','session043','session034','session032','session030','session028',
    'selector030','selector029','adapt028','learn026','dolly2_math_core','dolly2_fullgame_bridge',
    'dolly2_risk019','dolly2_risk023','check044')]
files+=['research/dolly2-017/evaluation-inputs/actor-8.npz','research/dolly2-026/policy.json',
    'research/dolly2-029/profiles.json','research/dolly2-030/profiles.json',
    'research/dolly2-032/policy.json','research/dolly2-034/policy.json']
files+=['research/dolly2-043/policy.json','research/dolly2-043/README.md']
for f in files:
    dest=out/f
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(f,dest)
shutil.copyfile('research/dolly2-043/README.md',out/'README.md')
(out/'sha256.json').write_text(json.dumps({f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in files},indent=2))
