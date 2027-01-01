"""The page as Vercel serves it, on this computer: python3 tools/serve.py [port], from the base folder after python3 live/web.py. Addresses without .html, and 404.html for the rest."""
import http.server,os,sys
from urllib.parse import unquote
root=os.path.abspath('web/public')
def there(f): # with exactly these capitals, which a Mac does not mind and Vercel does
    while len(f)>len(root):
        d,n=os.path.split(f)
        if not os.path.isdir(d) or n not in os.listdir(d): return False
        f=d
    return True
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self,path):
        f=os.path.normpath(os.path.join(root,unquote(path.split('?')[0].split('#')[0]).strip('/'))); return next((x for x in (f,f+'.html',f+'/index.html') if x.startswith(root) and os.path.isfile(x) and there(x)),root+'/nothing')
    def send_error(self,code,*a):
        if code!=404: return super().send_error(code,*a)
        b=open('web/public/404.html','rb').read(); self.send_response(404); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self,*a): pass
port=int(sys.argv[1]) if len(sys.argv)>1 else 4170; print(f'http://localhost:{port}'); http.server.ThreadingHTTPServer(('127.0.0.1',port),H).serve_forever()
