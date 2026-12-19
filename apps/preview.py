"""Serve only the requested file. Never expose the containing folder."""
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
import secrets,sys,time
def serve(path,seconds=60):
    content=Path(path).read_bytes()
    token='/'+secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_GET(self):
            if self.path!=token or self.headers.get('Host')!=host:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Security-Policy',"sandbox; default-src 'none'; style-src 'unsafe-inline'")
            self.send_header('Content-Length',str(len(content)))
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(content)
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        host='127.0.0.1:'+str(server.server_port)
        print('http://'+host+token,flush=True)
        server.timeout=.25
        end=time.monotonic()+seconds
        while time.monotonic()<end: server.handle_request()
if __name__=='__main__':serve(sys.argv[1])
