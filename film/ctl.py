"""python3 film/ctl.py 'js' : run a script in the film page and print what it returns. -t seconds to wait."""
import sys,urllib.request as r
a=sys.argv[1:];t=110
if a[0]=='-t':t=int(a[1]);a=a[2:]
js=sys.stdin.read() if a[0]=='-' else a[0]
print(r.urlopen(r.Request('http://127.0.0.1:8130/run?t=%d'%t,data=js.encode()),timeout=t+15).read().decode())
