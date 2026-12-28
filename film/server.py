"""Film rig server (localhost only). Serves the finished game unchanged from ../app, applying film-only edits in memory,
takes remote-control scripts for the film page, and pipes raw frames into ffmpeg."""
import http.server,os,re,json,queue,subprocess,threading,urllib.parse as U
D=os.path.dirname(os.path.abspath(__file__));APP=os.path.normpath(D+'/../app');Q=queue.Queue();RES={};EV={};ENC={}
def rep(s,a,b):
    assert s.count(a)==1,(a[:70],s.count(a));return s.replace(a,b)
def patch(name,s):
    if name=='index.html':
        s=s.replace('src="js/main.js"','src="/js/main.js"').replace('</body>','<script type="module" src="/film/film.js"></script></body>')
    if name=='js/kit.js': s=rep(s,"this.at(x,z,y,rot);for(const e of[-.62,.62])","this.at(x,z,y,rot);return this;for(const e of[-.62,.62])")  # no lettering anywhere
    if name=='js/world.js':
        s=rep(s,"update(t,p,dt,inside){","sky,sunv:sun,sea,ground:tm,update(t,p,dt,inside){")
        s=rep(s,"U.uCov.value=.555+","U.uCov.value=this.cov??.555+");s=rep(s,"if(!this.sp||this.sp.distanceTo(p)>5||this.leafy","if(!this.film&&(!this.sp||this.sp.distanceTo(p)>5||this.leafy")
        s=rep(s,"this.tk%this.leafy===0){","this.tk%this.leafy===0)){");s=rep(s,"sky.paint(renderer,1)}}}","if(!this.film)sky.paint(renderer,1)}}}")
    if name=='js/range.js': s=rep(s,"k.box('granite',-E+.012,.94,.55,.02,.56,5.9)","k.box('granite',-E+.026,.94,.55,.02,.56,5.9)")  # splashback clear of the wall behind it
    if name=='js/main.js': s=rep(s,"v.distanceTo(cam.position)-q.w*.55","v.distanceTo(window.mirrorAt||cam.position)-q.w*.55")  # a shot can pin the live mirror
    if name=='js/landmarks.js': s=rep(s,"s*(w/2-t/2),s*d/2,s*(w/2-t/2),-s*d/2,0,h,t,s>0?[{at:d/2,","s*(w/2-t/2),s*(d/2-t),s*(w/2-t/2),-s*(d/2-t),0,h,t,s>0?[{at:d/2-t,")  # walls meet instead of overlapping
    if name=='js/nature.js':
        s=rep(s,'return{cells,','return{cells,wide,')
        # aerial distance only: relief and tone for cliffs and scrub, and one unbroken sea out to the horizon
        s=rep(s,"diffuseColor.rgb=col;gH=","{float fz=smoothstep(25.,90.,dist);vec4 s1=texture2D(uN,gp.xz*.045),s2=texture2D(uN,gp.xz*.13+.3),s3=texture2D(uN,gp.xz*.41+.6);float tf=smoothstep(.42,.72,s1.g*.45+s2.r*.35+s3.g*.28);vec3 sc=mix(col*1.12,vec3(.030,.043,.016),tf*.80);sc=mix(sc,vec3(.21,.165,.085),smoothstep(.55,.8,s1.r*.6+s3.r*.4)*.4);col=mix(col,sc,fz*gr*(1.-rock)*.85);vec2 cv=vec2(rv.x+rv.y*.18,rv.y);vec4 c1=texture2D(uGd,cv*vec2(.013,.022)),c2=texture2D(uGd,cv*vec2(.047,.071)+.37),c3=texture2D(uGd,cv*vec2(.15,.21)+.71);farH=mix(tf*.55*gr,c1.b*2.6+c2.b*1.0+c3.b*.13,rock)*fz;vec3 rk=mix(vec3(.040,.035,.031),vec3(.33,.285,.235),smoothstep(.22,.80,c1.b*.42+c2.b*.36+c3.b*.28));rk=mix(rk,vec3(.055,.068,.028),smoothstep(.58,.78,s2.g*.6+c2.r*.5)*smoothstep(3.,12.,gp.y)*.75);float bank=smoothstep(.95,.84,gs)*(1.-gr)*(1.-sand)*step(1.5,gp.y);col=mix(col,rk,max(rock,bank*.8)*fz*.85);farH=max(farH,bank*(c1.b*1.6+c2.b*.8+c3.b*.3)*fz);}diffuseColor.rgb=col;gH=")
        s=rep(s,"float cShade,wet,gH;","float cShade,wet,gH,farH;")
        s=rep(s,"{float f=1.-smoothstep(14.,46.+60.*rock,dist);","if(farH>0.){vec3 px=dFdx(-vViewPosition),py=dFdy(-vViewPosition),x1=cross(py,normal),x2=cross(normal,px);float dt=dot(px,x1);vec3 gd=sign(dt)*(dFdx(farH)*x1+dFdy(farH)*x2);normal=normalize(abs(dt)*normal-gd*.85);}{float f=1.-smoothstep(14.,46.+60.*rock,dist);")
        s=rep(s,"GQ=gr(wq);float sd=GQ.g;wdep=max(wp.y-GQ.r,0.);","GQ=gr(wq);{vec2 ed=abs(wq);float e=smoothstep(425.,472.,max(ed.x,ed.y));GQ.r=mix(GQ.r,-16.,e);GQ.g=mix(GQ.g,90.,e);}float sd=GQ.g;wdep=max(wp.y-GQ.r,0.);")
        s=rep(s,"clamp(max(op,foamA*.94),.0,.985)*smoothstep(.0,.03,wdep)","clamp(max(max(op,foamA*.94),smoothstep(7.,11.,wdep)),.0,1.)*smoothstep(.0,.03,wdep)")
        s=rep(s,"if(any(lessThan(u,vec2(.001)))||any(greaterThan(u,vec2(.999))))return vec4(-14.,90.,0.,1.);","if(any(lessThan(u,vec2(.001)))||any(greaterThan(u,vec2(.999))))return vec4(-16.,90.,0.,1.);")
    if name=='js/sky.js':
        s=rep(s,"export function makeSky(){","export function makeSky(){const cv=(a,b,c)=>({value:new T.Vector3(a,b,c)});Object.assign(U,{uZ:cv(.07,.185,.43),uH:cv(.4,.585,.76),uK:cv(.8,.8,.76),uG:cv(1,.86,.64),uGs:{value:1},uCL:cv(1.95,1.86,1.72),uCA:cv(1,1,1),uDisc:{value:26}});")
        i=s.index("const AIR=`");j=s.index("`;",i)
        s=s[:i]+"const AIR=`uniform vec3 uZ,uH,uK,uG;uniform float uGs,uDisc;vec3 airCol(vec3 v){float y=max(v.y,0.),s=max(dot(v,uSun),0.),air=exp(-y*4.2);vec3 c=mix(uZ,uH,pow(air,1.1));vec2 sh=normalize(uSun.xz),vh=normalize(v.xz+1e-5);float side=.5+.5*dot(sh,vh);c=mix(c,uK*mix(.55,1.1,side*side),pow(air,5.)*.75);return c+uG*uGs*(pow(s,3.)*.10+pow(s,14.)*.22+pow(s,90.)*.55);}\\n"+s[j:]
        s=rep(s,"uniform float tB;","uniform float tB;uniform vec3 uCL,uCA;");s=rep(s,"vec3 k=vec3(1.95,1.86,1.72)*lit","vec3 k=uCL*lit");s=rep(s,"mix(vec3(.46,.53,.63),vec3(.74,.82,.92),h)*.66","uCA*mix(vec3(.46,.53,.63),vec3(.74,.82,.92),h)*.66")
        s=rep(s,"c+=T1*ci*vec3(.95,.97,1.);","c+=T1*ci*uCL*.5;");s=rep(s,"vec3(1.,.9,.72)*pow(s,2600.)*26.","uG*pow(s,2600.)*uDisc")
    return s
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def out(s,b,t='text/plain',c=200):
        if isinstance(b,str):b=b.encode()
        s.send_response(c);s.send_header('Content-Type',t);s.send_header('Content-Length',str(len(b)));s.send_header('Cache-Control','no-store');s.end_headers();s.wfile.write(b)
    def do_GET(s):
        p=U.urlparse(s.path).path.lstrip('/') or 'index.html'
        if p=='cmd':
            try:s.out(json.dumps(Q.get(timeout=20)),'application/json')
            except queue.Empty:s.out('null','application/json')
            return
        base,rel=(D,p[5:]) if p.startswith('film/') else (APP,p);f=os.path.normpath(os.path.join(base,rel))
        if not f.startswith(base+os.sep) or not os.path.isfile(f):return s.out('no',c=404)
        t={'.js':'text/javascript','.html':'text/html','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'}.get(os.path.splitext(f)[1],'application/octet-stream');b=open(f,'rb').read()
        if base==APP and t.startswith('text/'):b=patch(rel,b.decode()).encode()
        s.out(b,t)
    def do_POST(s):
        u=U.urlparse(s.path);a=dict(U.parse_qsl(u.query));b=s.rfile.read(int(s.headers.get('Content-Length',0)))
        if s.headers.get('Origin') not in(None,'http://127.0.0.1:8130'):return s.out('no',c=403)
        if u.path=='/run':
            i=str(len(RES)+len(EV)+1);EV[i]=threading.Event();Q.put({'id':i,'js':b.decode()});EV[i].wait(float(a.get('t','110')));s.out(RES.get(i,'PENDING '+i))
        elif u.path=='/get':s.out(RES.get(a['id'],'PENDING'))
        elif u.path=='/res':
            RES[a['id']]=b.decode();(a['id'] in EV) and EV[a['id']].set();s.out('ok')
        elif u.path=='/still' and re.fullmatch(r'[\w.-]+',a['n']):open(D+'/stills/'+a['n'],'wb').write(b);s.out('ok')
        elif u.path=='/open' and re.fullmatch(r'[\w-]+',a['s']):
            for e in ENC.values():e.kill()
            ENC.clear();ENC[a['s']]=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',a['w']+'x'+a['h'],'-r',a['fps'],'-i','-','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le','-c:v','hevc_videotoolbox','-profile:v','main10','-b:v',a.get('br','260M'),'-tag:v','hvc1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',D+'/shots/'+a['s']+'.mov'],stdin=subprocess.PIPE);s.out('ok')
        elif u.path=='/frame':ENC[a['s']].stdin.write(b);s.out('ok')
        elif u.path=='/close':
            e=ENC.pop(a['s']);e.stdin.close();s.out(str(e.wait()))
        else:s.out('no',c=404)
    def log_message(s,*a):pass
if __name__=='__main__':http.server.ThreadingHTTPServer(('127.0.0.1',8130),H).serve_forever()
