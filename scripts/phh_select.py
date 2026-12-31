"""Extract only raw 2017 Slumbot PHHS files from the pinned academic dataset."""
from phh_remote import Remote
from pathlib import Path
import hashlib, json, zlib, struct, zipfile
folder=Path('research/dolly-acpc')
table=json.loads((folder/'records.json').read_text())
remote=Remote()
assert remote.size==20289230983
out=Path('subset')
out.mkdir()
evidence={}
for start in range(0,len(table),32):
    group=table[start:start+32]
    remote.fetch(group[0][1],group[-1][1]+group[-1][2]+512)
    for path,offset,size,full,crc in group:
        remote.seek(offset)
        hd=remote.read(30)
        assert hd[:4]==b'PK\x03\x04' and struct.unpack_from('<H',hd,8)[0]==8
        name,extra=struct.unpack_from('<HH',hd,26)
        assert remote.read(name).decode()==path
        remote.read(extra)
        body=zlib.decompress(remote.read(size),-15)
        assert len(body)==full and zlib.crc32(body)==crc
        name=Path(path).name
        assert name not in evidence and '.Slumbot.' in name and name.endswith('.phhs')
        if not evidence:print(body[:1900])
        evidence[name]=hashlib.sha256(body).hexdigest()
        (out/name).write_bytes(body)
assert len(table)==len(evidence)
(out/'sha.json').write_text(json.dumps(evidence,sort_keys=True,indent=2))
(out/'NOTICE.txt').write_bytes((folder/'NOTICE.txt').read_bytes())
print('records',len(evidence),'bytes fetched',remote.used)
