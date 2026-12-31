"""Read selected archived match records only. No live poker endpoints."""
import io, urllib.request, zipfile, re, time, collections, json, os, hashlib
URL='https://zenodo.org/records/17136841/files/poker-hand-histories.zip'
class Remote(io.RawIOBase):
    def __init__(self):
        self.a=0
        self.pos=0
        self.used=0
        for url in (URL,URL+'?download=1','https://zenodo.org/api/records/17136841/files/poker-hand-histories.zip/content'):
            self.url=url
            try:
                self.fetch(0,63)
                return
            except Exception as e:print(url,repr(e),flush=True)
        raise RuntimeError('No remote ZIP range supported')
    def fetch(self,a,b):
        if self.used+(b-a+1)>650_000_000:raise RuntimeError('range budget')
        for i in range(3):
            try:
                req=urllib.request.Request(self.url,headers={'Range':f'bytes={a}-{b}','Accept-Encoding':'identity','User-Agent':'Dolly-academic/1.0 (GH Actions, selected public ACPC records)'})
                with urllib.request.urlopen(req,timeout=70) as r:
                    cr=r.headers.get('Content-Range','')
                    if r.status!=206 or not cr.startswith(f'bytes {a}-{b}/'):raise ValueError((r.status,cr,r.headers.get('content-length')))
                    self.size=int(cr.split('/')[-1])
                    self.buf=r.read(b-a+2)
                    assert len(self.buf)==b-a+1
                    self.a=a
                    self.used+=len(self.buf)
                    print('range',a,b,self.size,flush=True)
                    return
            except ValueError:raise
            except Exception:
                if i>=2:raise
                time.sleep(6*(i+1))
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,n,whence=0):
        self.pos=(0,self.pos,self.size)[whence]+n
        if self.pos<0:raise OSError()
        return self.pos
    def read(self,n=-1):
        p=self.pos
        end=self.size if n<0 else min(p+n,self.size)
        if p>=end:return b''
        if not self.a<=p<=end<=self.a+len(self.buf):
            self.fetch(max(0,p-65536),min(self.size-1,max(p+2**20,end)-1))
        self.pos=end
        return self.buf[p-self.a:end-self.a]
if __name__=='__main__':
    remote=Remote()
    z=zipfile.ZipFile(remote)
    rows=[[f.filename,f.header_offset,f.compress_size,f.file_size,f.CRC] for f in z.infolist() if any(s in f.filename.lower() for s in ['acpc','2017','2016','slumbot']) and not f.is_dir()]
    print(len(z.infolist()),len(rows),z.namelist()[:4])
    for term in ('2017','2016','slumbot','acpc'):
        m=[r for r in rows if term in r[0].lower()]
        print(term,len(m),m[:2],m[-2:])
    with open('index.json','w') as out:json.dump(rows,out)
