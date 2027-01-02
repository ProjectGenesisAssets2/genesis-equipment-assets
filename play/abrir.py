"""Single-user loopback server. No remote assets, logs or network calls."""
import sys,os,json,csv,io,threading,webbrowser,secrets,hashlib
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
BASE=Path(__file__).resolve().parent
if __name__=='__main__':os.chdir(BASE)
from mesa import Mesa

def verify():
    for key,value in json.loads((BASE/'policy.json').read_text())['files'].items():
        if hashlib.sha256((BASE/key).read_bytes()).hexdigest()!=value:raise RuntimeError('Archivo alterado: '+key)

class MesaHTTP(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send_data(self,body,mime='application/json',status=200,filename=None):
        self.send_response(status)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src data:; frame-ancestors 'none'; base-uri 'none'")
        if filename:self.send_header('Content-Disposition','attachment; filename="'+filename+'"')
        self.end_headers()
        self.wfile.write(body)

    def serve(self,post):
        box=self.server
        if self.headers.get('Host')!=box.addr or not self.path.startswith(box.prefix):return self.send_error(404)
        path=self.path[len(box.prefix):]
        if not post and path=='':return self.send_data((BASE/'mesa.html').read_bytes(),'text/html')
        with box.lock:
            m=box.table
            if not post and path in ('historial.json','historial.csv'):
                if path.endswith('json'):
                    raw=json.dumps(m.records,ensure_ascii=False,indent=2)
                    return self.send_data(raw.encode(),filename=path)
                buf=io.StringIO()
                writer=csv.writer(buf)
                keys=['mano','jugadores','boton','cartas','mesa','resultado','neto_bb','acumulado_bb','pozo_bb','ganadores','acciones']
                writer.writerow(keys)
                for item in m.records:
                    writer.writerow([json.dumps(item[k],ensure_ascii=False) if isinstance(item[k],list) else item[k] for k in keys])
                return self.send_data(buf.getvalue().encode('utf-8-sig'),'text/csv',filename=path)
            if path!='estado':return self.send_error(404)
            if post:
                if self.headers.get('Origin')!='http://'+box.addr or self.headers.get_content_type()!='application/json':
                    return self.send_error(403)
                try:
                    n=int(self.headers.get('Content-Length','0'))
                    if not 0<n<=512:return self.send_error(400)
                    data=json.loads(self.rfile.read(n))
                    if data['rev']!=box.rev:return self.send_error(409)
                    action=data['action']
                    if action=='exit':
                        self.send_data(b'{}')
                        threading.Thread(target=box.shutdown,daemon=True).start()
                        return
                    if action=='new':
                        m=box.table=Mesa(data['n'])
                    elif action=='next':m.deal()
                    elif action=='ai':m.ai()
                    elif not m.done and m.order[m.actor]==0:m.act(action,data.get('amount'))
                    else:return self.send_error(409)
                    box.rev+=1
                except (TypeError,KeyError,ValueError):
                    return self.send_error(400)
            self.send_data(json.dumps(dict(**m.view(),rev=box.rev),ensure_ascii=False).encode())

    def do_GET(self):self.serve(False)
    def do_POST(self):self.serve(True)

if __name__=='__main__':
    if (BASE/'policy.json').is_file():verify()
    with ThreadingHTTPServer(('127.0.0.1',0),MesaHTTP) as box:
        box.lock=threading.Lock()
        box.table=Mesa()
        box.rev=1
        box.addr='127.0.0.1:'+str(box.server_port)
        box.prefix='/'+secrets.token_urlsafe(24)+'/'
        url='http://'+box.addr+box.prefix
        print('Dolly | Abrí este enlace si el navegador no se inicia',flush=True)
        print(url,flush=True)
        if '--test' not in sys.argv:webbrowser.open(url)
        box.serve_forever()
