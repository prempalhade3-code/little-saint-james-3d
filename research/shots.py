"""Local helper for photo-beside-render checks. Serves this folder on localhost:8124 and stores renders posted by the app.
Photos are shown from their Wikimedia Commons previews and are not saved."""
import http.server,json,os,re,functools
D=os.path.dirname(os.path.abspath(__file__));OK=('http://localhost:8123',)
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(s):
        if s.headers.get('Origin') in OK: s.send_header('Access-Control-Allow-Origin',s.headers['Origin'])
        s.send_header('Cache-Control','no-store');super().end_headers()
    def do_POST(s):
        n=int(s.headers.get('Content-Length',0));m=re.fullmatch(r'/save/([a-z0-9_-]+)\.(jpg|json)',s.path)
        if s.headers.get('Origin') not in OK or not m or n>8_000_000: s.send_response(400);s.end_headers();return
        open(os.path.join(D,'compare',m[1]+'.'+m[2]),'wb').write(s.rfile.read(n));s.send_response(200);s.end_headers();s.wfile.write(b'ok')
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',8124),functools.partial(H,directory=D)).serve_forever()
