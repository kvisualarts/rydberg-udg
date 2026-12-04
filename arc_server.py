"""Local-only ARC bridge. Run with your existing ARC 3.10.2 Python interpreter."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from importlib.metadata import version
from functools import lru_cache
import json, math, webbrowser, threading

HOST, PORT = '127.0.0.1', 8765
ORIGIN = f'http://{HOST}:{PORT}'
INDEX = Path(__file__).with_name('index.html')
SPECIES = {'Cs133':'Caesium','Rb85':'Rubidium85','Rb87':'Rubidium87','Na23':'Sodium','K39':'Potassium39','K40':'Potassium40','K41':'Potassium41','Li6':'Lithium6','Li7':'Lithium7'}
STATES = {'S1/2':(0,.5),'P1/2':(1,.5),'P3/2':(1,1.5),'D3/2':(2,1.5),'D5/2':(2,2.5)}

def validate(obj):
    if not isinstance(obj,dict): raise ValueError('Expected JSON object')
    species,orbital=obj['species'],obj['orbital']
    if species not in SPECIES or orbital not in STATES: raise ValueError('Unsupported species/state')
    def num(k,lo,hi,integer=False):
        x=obj[k]
        if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or not lo<=x<=hi or (integer and x!=int(x)): raise ValueError('Invalid '+k)
        return int(x) if integer else float(x)
    n=num('n',20,150,True); l,j=STATES[orbital]; mj=num('mj',-j,j)
    if abs(mj+j-round(mj+j))>1e-9: raise ValueError('Invalid mj')
    return species,n,orbital,mj,num('theta',0,180),num('phi',0,360),num('nrange',1,10,True),num('energy',1,100)

@lru_cache(maxsize=128)
def calculate(species,n,orbital,mj,theta,phi,nrange,energy):
    import arc
    import numpy as np
    ver=version('ARC-Alkali-Rydberg-Calculator')
    if ver!='3.10.2': raise RuntimeError(f'ARC {ver} found; this bridge requires 3.10.2 for verified eigenvector layout.')
    l,j=STATES[orbital]; atom=getattr(arc,SPECIES[species])()
    p=arc.PairStateInteractions(atom,n,l,j,n,l,j,mj,mj,interactionsUpTo=1)
    # ARC 3.10.2 returns channel-by-basis eigenvectors; ascending mj grid.
    dg=p.getC6perturbatively_anglePairs([[math.radians(theta),math.radians(phi)]],nrange,energy*1e9,degeneratePerturbation=True)
    vals,vecs=dg[0],dg[1]
    vals=np.asarray(vals[0],dtype=float).reshape(-1); vec=np.asarray(vecs[0],dtype=complex)
    dim=int(2*j+1); idx=int(round(mj+j))*dim+int(round(mj+j))
    if vec.shape!=(len(vals),dim*dim): raise RuntimeError('Unexpected ARC eigenvector dimensions')
    weights=abs(vec[:,idx])**2; total=float(weights.sum())
    if not np.all(np.isfinite(vals)) or not np.all(np.isfinite(weights)) or not math.isclose(total,1,rel_tol=1e-6,abs_tol=1e-6): raise RuntimeError('Invalid C6 eigenchannels')
    weights/=total; c6=float(np.dot(weights,vals)); rms=float(np.sqrt(np.dot(weights,(vals-c6)**2)))
    return {'ok':True,'version':ver,'c6':c6,'rms':rms,'max_weight':float(weights.max()),'channels':vals.tolist(),'weights':weights.tolist(),'method':'degenerate perturbation, prepared-state weighted mean','unit':'GHz um^6 (C6/2pi), ARC convention V=-C6/R^6'}

class Handler(BaseHTTPRequestHandler):
    def send_json(self,status,obj):
        b=json.dumps(obj,allow_nan=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
    def host_ok(self): return self.headers.get('Host')==f'{HOST}:{PORT}'
    def do_GET(self):
        if not self.host_ok(): self.send_error(403);return
        if self.path.split('?')[0] not in ('/','/index.html'): self.send_error(404);return
        b=INDEX.read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(b)
    def do_POST(self):
        # No CORS: only the local page may access ARC. Prevent cross-origin jobs.
        if not self.host_ok() or self.headers.get('Origin')!=ORIGIN or self.path!='/api/c6' or self.headers.get('Content-Type','').split(';')[0]!='application/json': self.send_json(403,{'ok':False,'error':'Local same-origin JSON only'});return
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 1<=length<=8192: raise ValueError('Invalid request size')
            args=validate(json.loads(self.rfile.read(length)));before=calculate.cache_info().hits;result=dict(calculate(*args));result['cached']=calculate.cache_info().hits>before
            self.send_json(200,result)
        except Exception as e:
            self.send_json(400,{'ok':False,'error':str(e)})

if __name__=='__main__':
    print(f'Local ARC bridge: {ORIGIN}/ (Ctrl+C to stop)',flush=True)
    server=HTTPServer((HOST,PORT),Handler)
    threading.Timer(.5,lambda:webbrowser.open(ORIGIN+'/')).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
