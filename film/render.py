"""python3 film/render.py [--w 3840 --fps 60 --n 0 --tag x] shots... : renders shots one after another. If the browser dies, restarts it and redoes that shot."""
import argparse,subprocess,time,json,os,urllib.request as r
a=argparse.ArgumentParser();a.add_argument('shots',nargs='*');a.add_argument('--w',type=int,default=3840);a.add_argument('--fps',type=int,default=60);a.add_argument('--n',type=int,default=0);a.add_argument('--tag',default='');a.add_argument('--br',default='260M');a=a.parse_args()
D=os.path.dirname(os.path.abspath(__file__))
def run(js,t=60):return r.urlopen(r.Request('http://127.0.0.1:8130/run?t=%d'%t,data=js.encode()),timeout=t+20).read().decode()
def shot(s):
    run("await import('/film/shots.js?v='+Date.now());window.done=null;window.prog=null;F.render('%s',{w:%d,h:%d,fps:%d,n:%s,out:'%s',br:'%s'}).then(x=>done=x,e=>done=['ERR',e.message]);return 1"%(s,a.w,a.w*9//16,a.fps,a.n or 'undefined',s+a.tag,a.br))
    last=None
    while 1:
        time.sleep(6);q=run("return {done,prog,errs}",45)
        if q.startswith('PENDING'):raise RuntimeError('browser not answering at %s'%last)
        q=json.loads(q);last=q['prog']
        if q['done']:
            if q['done'][0]=='ERR':raise RuntimeError(q['done'][1])
            return q['done'],q['errs']
S=a.shots or json.loads(run("await import('/film/shots.js?v='+Date.now());return ORDER"))
for s in S:
    for k in range(4):
        try:print(s,*shot(s),flush=True);break
        except Exception as e:print(s,'retry',e,flush=True);subprocess.run([D+'/restart.sh'],stdout=subprocess.DEVNULL);time.sleep(2)
