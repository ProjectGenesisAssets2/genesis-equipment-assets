"""Inventory only. Never download or execute third-party models in this probe."""
import json,os,subprocess,shutil
from pathlib import Path
import gdown
p=Path('decisionholdem-reference/PokerAI')
expected={'sevencards_strength.bin','preflop_hand_cluster.bin','flop_hand_cluster.bin','turn_hand_cluster.bin','river_hand_cluster.bin','blueprint_strategy.dat','preflopallin1326.1225.bin'}
out=dict(source='a9ea9a545c7bb24f4e657bc6d1f75af66aa1bb51',cpu=os.cpu_count(),ram_kib=int(Path('/proc/meminfo').read_text().splitlines()[0].split()[1]),free_bytes=shutil.disk_usage('.').free,expected=sorted(expected))
out['binaries']=[dict(name=x.name,bytes=x.stat().st_size,elf_header=subprocess.run(['readelf','-h',str(x)],capture_output=True,text=True).stdout) for x in p.glob('*.so')]
try:
    listing=gdown.download_folder(id='1zTAm0AyRCoxP61cMJNUdt9CCMHevWOCz',quiet=True,skip_download=True,use_cookies=False)
    if listing is None:raise RuntimeError('public inventory unavailable')
    names=[Path(x.local_path).name for x in listing]
    out['mirror_files']=names
    seen=set(names)
    if 'blueprint_stgy.dat' in seen:seen.add('blueprint_strategy.dat')
    out['missing']=sorted(expected-seen)
except Exception as e:
    out['mirror_error']=type(e).__name__+': '+str(e)[:400]
out['status']='inventory only; no match, no data verification and no claim of compatibility'
Path('decisionholdem-preflight.json').write_text(json.dumps(out,indent=2))
print('DECISION_PREFLIGHT'+json.dumps(out),flush=True)
