"""Loopback-only web server. For local portfolio demonstrations, not public deployment."""
import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from colab import Index, Workflow, LLM, ROOT


def make_server(index, workflow, port):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass  # no student prompts or answers in logs
        def send(self,code,body,kind):
            self.send_response(code)
            self.send_header('Content-Type',kind)
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Security-Policy',"default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
            self.end_headers(); self.wfile.write(body)
        def json(self,code,data):
            self.send(code,json.dumps(data,ensure_ascii=False).encode(),'application/json; charset=utf-8')
        def do_GET(self):
            path=urlsplit(self.path).path
            if path=='/api/info':
                self.json(200,{'documents':sorted({r.file for r in index.rows}),'chunks':len(index.rows),
                    'demo':index.demo,'warnings':index.warnings,'engine':'llm' if workflow.llm else 'extractive demo'})
            elif path in ('/','/style.css','/app.js'):
                filename={'/':'index.html','/style.css':'style.css','/app.js':'app.js'}[path]
                kind={'/':'text/html','/style.css':'text/css','/app.js':'application/javascript'}[path]
                self.send(200,(ROOT/'web'/filename).read_bytes(),kind+'; charset=utf-8')
            else:
                self.json(404,{'error':'Not found'})
        def do_POST(self):
            if self.path!='/api/run':
                return self.json(404,{'error':'Not found'})
            origin=self.headers.get('Origin')
            # No cross-origin requests; protect localhost from browser-based CSRF.
            if origin and origin not in (f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'):
                return self.json(403,{'error':'Origin not allowed'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':
                return self.json(415,{'error':'JSON required'})
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=16000:
                    return self.json(413,{'error':'Request too large or empty'})
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict): raise ValueError('Expected JSON object')
                result=workflow.run(data.get('query'),data.get('mode','tutor'),data.get('language','English'),data.get('quiz_id'))
                self.json(200,result)
            except (ValueError,TypeError) as exc:
                self.json(400,{'error':str(exc)})
    return HTTPServer(('127.0.0.1',port),Handler)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--data',default=str(ROOT/'data')); p.add_argument('--port',type=int,default=8000); p.add_argument('--llm',action='store_true')
    args=p.parse_args(); index=Index.load(Path(args.data)); workflow=Workflow(index,LLM() if args.llm else None)
    print(f'Indexed {len(index.rows)} chunks. Open http://127.0.0.1:{args.port}. Mode: '+('LLM' if args.llm else 'extractive demo'))
    for warning in index.warnings: print(warning)
    if args.llm: print('LLM endpoint receives selected course excerpts and your input. Use a local endpoint or obtain permission before using a remote provider.')
    try: make_server(index,workflow,args.port).serve_forever()
    except KeyboardInterrupt: pass
