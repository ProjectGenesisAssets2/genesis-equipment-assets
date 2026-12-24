from pathlib import Path
import json
rows=[json.loads(Path(f'parity073-{j}/parity073.json').read_text()) for j in range(45)]
assert all(r[0]==j%9+2 for j,r in enumerate(rows))
print('PARITY073'+json.dumps(dict(hands=45*250,decisions=sum(r[1] for r in rows),edits=sum(r[2] for r in rows))))
