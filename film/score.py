"""Original score and sound design, made from nothing but arithmetic. 48 kHz stereo, 96 BPM, one bar = 2.5 s, locked to the cuts."""
import numpy as np,wave,sys
SR=48000;DUR=67.5;N=int(SR*DUR);R=np.random.default_rng(7);BUS={k:np.zeros((N,2),np.float64) for k in('dry','hall','room')}
hz=lambda m:440*2**((m-69)/12);tt=lambda d:np.arange(int(d*SR))/SR
def put(x,t,g=1,pan=0,hall=.3,room=0,dry=1):
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    i=int(round(t*SR));s=max(0,-i);i=max(0,i);x=x[s:s+N-i]*g
    for b,w in(('dry',dry),('hall',hall),('room',room)):
        if w:BUS[b][i:i+len(x)]+=x*w
def env(d,a,r,s=1,curve=1.5):
    n=int(d*SR);e=np.ones(n)*s;a=min(int(a*SR),n);r=min(int(r*SR),n);e[:a]*=np.linspace(0,1,a)**curve;e[n-r:]*=np.linspace(1,0,r)**curve;return e
def filt(x,lo=None,hi=None,sl=2):
    n=len(x);F=np.fft.rfft(x,2*n if n<2**21 else n,axis=0);f=np.fft.rfftfreq((F.shape[0]-1)*2,1/SR);H=np.ones_like(f)
    if hi:H*=1/np.sqrt(1+(f/hi)**(2*sl))
    if lo:H*=1/np.sqrt(1+(lo/np.maximum(f,1e-3))**(2*sl))
    return np.fft.irfft(F*(H[:,None] if x.ndim>1 else H),axis=0)[:n]
noise=lambda d:R.standard_normal(int(d*SR))
def table(f0,amp,nh=None):
    n=8192;x=np.arange(n)/n;nh=nh or int(min(9000/f0,160));return sum(amp(k*f0,k)*np.sin(2*np.pi*(k*x)+R.random()*6.28*0) for k in range(1,nh+1))
def osc(tb,f):ph=np.cumsum(f)/SR;p=(ph+R.random())%1*len(tb);i=p.astype(int);w=p-i;return tb[i]*(1-w)+tb[(i+1)%len(tb)]*w
def glide(d,pts):t=tt(d);return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
# ---- string section: many players, each a little out, dark table crossfaded to bright as they press
def strings(m,d,g=1,t0=0,a=.8,r=1.2,bright=.4,n=9,trem=0,swell=None,pan=0,hall=.55,spread=.8):
    f0=hz(m);body=lambda f:1+.9*np.exp(-((f-450)/200)**2)+.7*np.exp(-((f-1100)/350)**2)+.6*np.exp(-((f-2600)/700)**2);D=table(f0,lambda f,k:body(f)/k**1.7);B=table(f0,lambda f,k:body(f)/k**1.0);t=tt(d);L=np.zeros((len(t),2));sw=np.ones(len(t)) if swell is None else np.interp(t/d,np.linspace(0,1,len(swell)),swell)
    for i in range(n):
        dt=R.normal(0,.07);vib=.10*np.sin(2*np.pi*(5+R.random())*t+R.random()*6)*np.clip(t/1.2,0,1);f=f0*2**((dt+vib+.03*np.interp(t,np.linspace(0,d,int(d*3)+2),R.standard_normal(int(d*3)+2)))/12)
        ph=np.cumsum(f)/SR+R.random();p=ph%1*8192;j=p.astype(int);b=np.clip(bright*sw,0,1);x=D[j%8192]*(1-b)+B[j%8192]*b
        if trem:x=x*(.45+.55*np.abs(np.sin(np.pi*(trem+R.normal(0,.5))*t+R.random()*3)))
        q=pan+spread*(2*(i+.5)/n-1);L[:,0]+=x*np.cos((q+1)*np.pi/4);L[:,1]+=x*np.sin((q+1)*np.pi/4)
    L*=(env(d,a,r)*sw)[:,None]/n;put(L,t0,g*.34,hall=hall)
# ---- voices with no words: a sung vowel shaped by its formants, breath and slow vibrato
VOW={'ah':[(700,90,1),(1150,110,.6),(2700,160,.28),(3500,200,.18)],'oo':[(330,60,1),(720,90,.35),(2400,160,.07),(3300,200,.05)],'mm':[(260,60,1),(1000,150,.10),(2200,200,.04),(3000,200,.02)]}
def voice(line,d,vow,t0,g,n=5,pan=0,hall=1.1,dry=.25,a=1.2,r=1.8,spread=.7,oct=0):
    t=tt(d);m=np.interp(t,[p[0] for p in line],[p[1] for p in line]);k=int(.16*SR);m=np.convolve(np.pad(m,k,'edge'),np.hanning(2*k+1)/np.hanning(2*k+1).sum(),'same')[k:-k];f0=hz(m.mean());nh=int(5200/f0);am=lambda v:np.array([sum(A/(1+((q*f0-F)/W)**2) for F,W,A in VOW[v])/q**.55 for q in range(1,nh+1)]);A0,A1=am(vow[0]),am(vow[1]);mx=np.interp(t,[0,d*.35,d*.7,d],[0,1,1,0]);L=np.zeros((len(t),2))
    for i in range(n):
        f=hz(m+R.normal(0,.09)+.22*np.sin(2*np.pi*(4.7+R.random()*.8)*t+R.random()*6)*np.clip(t/1.8-.2,0,1));ph=2*np.pi*(np.cumsum(f)/SR+R.random());x=np.zeros(len(t))
        for q in range(1,nh+1):x+=(A0[q-1]*(1-mx)+A1[q-1]*mx)*np.sin(q*ph+q*q*.3)
        b=filt(noise(d),500,3500)*.035;x=x*(1+.10*np.interp(t,np.linspace(0,d,int(d*6)+2),R.standard_normal(int(d*6)+2)))+b;p=pan+spread*(2*(i+.5)/n-1) if n>1 else pan;L[:,0]+=x*np.cos((p+1)*np.pi/4);L[:,1]+=x*np.sin((p+1)*np.pi/4)
    put(L*env(d,a,r)[:,None]/n,t0,g*.42,hall=hall,dry=dry)
# ---- drums, hits, brass
def boom(t0,g=1,f=(110,33),d=3.2,click=.5):
    t=tt(d);ph=2*np.pi*np.cumsum(f[1]+(f[0]-f[1])*np.exp(-t*16))/SR;x=np.sin(ph)*np.exp(-t*1.7)+.35*np.sin(2*ph)*np.exp(-t*4);x=np.tanh(x*1.8);n=filt(noise(.5),60,1800);x[:len(n)]+=n*np.exp(-tt(.5)*16)*click*.5;put(x,t0,g*.75,hall=.22)
def drum(t0,g=1,f=62,pan=0,d=.9):t=tt(d);ph=2*np.pi*np.cumsum(f*(1+1.1*np.exp(-t*38)))/SR;x=np.sin(ph)*np.exp(-t*6.5)+.5*filt(noise(d),120,1600)*np.exp(-t*30);put(np.tanh(1.4*x),t0,g*.5,pan,hall=.42)
def brass(t0,ms,d=3.6,g=1,bend=0):
    t=tt(d);L=np.zeros((len(t),2))
    for m in ms:
        f0=hz(m);D=table(f0,lambda f,k:1/k**1.9);B=table(f0,lambda f,k:np.exp(-f/2600)/k**.55);b=np.clip(np.exp(-t*1.25)*np.clip(t/.05,0,1),0,1)
        for i in range(5):f=f0*2**((R.normal(0,.08)-bend*np.clip(t-.4,0,9)/d+.25*np.exp(-t*20))/12);p=((np.cumsum(f)/SR+R.random())%1*8192).astype(int);x=D[p]*(1-b)+B[p]*b*1.3;q=.8*(2*i/4-1);L[:,0]+=x*np.cos((q+1)*np.pi/4);L[:,1]+=x*np.sin((q+1)*np.pi/4)
    L=np.tanh(L/len(ms)*.75)*env(d,.03,d*.75,curve=1.3)[:,None];put(L,t0,g*.62,hall=.5)
def metal(t0,g=1,d=4,base=310,pan=0):t=tt(d);x=sum(np.sin(2*np.pi*base*q*t+R.random()*6)*np.exp(-t*(.7+.35*i))/(i+1.4) for i,q in enumerate([1,1.503,2.09,2.71,3.77,5.13,6.41]));put(x*np.clip(t/.004,0,1),t0,g*.16,pan,hall=1)
def riser(t0,d,g=1,top=6500):
    t=tt(d);u=t/d;x=noise(d);o=np.zeros(len(t))
    for a,b in((200,700),(600,1900),(1700,4200),(3800,top)):c=((a+b)/2)/top;o+=filt(x,a,b)*np.clip(1-np.abs(u-c)*1.7,0,1)
    f=80*2**(u**1.6*2.0);o=o*.8+.28*np.sin(2*np.pi*np.cumsum(f)/SR)*u;put(o*u**2.6*np.clip((d-t)/.03,0,1),t0,g*.42,hall=.35)
def whoosh(t0,d=.9,g=1,pan=(-.7,.7)):t=tt(d);u=t/d;x=filt(noise(d),250,2600)*np.sin(np.pi*u**1.5)**2;p=np.interp(u,[0,1],pan);put(np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],1),t0-d*.55,g*.22,hall=.4)
def rev(t0,d=1.6,g=1):t=tt(d);x=filt(noise(d),180,5200)*np.exp((t-d)*3.4);put(x*np.clip((d-t)/.01,0,1),t0-d,g*.4,hall=.5)
def pluck(m,t0,g=1,pan=0,d=2.6,hall=.8):f=hz(m);t=tt(d);x=sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0006*k*k)*t)*np.exp(-t*(1.3+.75*k))/k**1.5 for k in range(1,11));x[:900]+=filt(noise(900/SR),200,2500)[:900]*np.linspace(1,0,900)*.08;put(x*np.clip(t/.006,0,1),t0,g*.3,pan,hall=hall,room=.3)
SP={}
def spic(m,t0,g=1,pan=0,br=.5):
    k=(m,br)
    if k not in SP:
        d=.34;t=tt(d);f0=hz(m);tb=table(f0,lambda f,q:np.exp(-f/(1200+3600*br))/q**.75*(1+.8*np.exp(-((f-500)/250)**2)));SP[k]=sum(osc(tb,np.full(len(t),f0*2**(R.normal(0,.06)/12))) for _ in range(5))/5*np.exp(-t*11)*np.clip(t/.004,0,1)+filt(noise(d),900,5000)*np.exp(-t*70)*.12
    put(SP[k]*(1+R.normal(0,.05)),t0+R.normal(0,.003),g*.34,pan,hall=.32)
def tick(t0,g=1,pan=.3,f=2300):t=tt(.09);put((np.sin(2*np.pi*f*t)*.5+filt(noise(.09),1800,7000)*.8)*np.exp(-t*90),t0,g*.14,pan,hall=.25,room=.7)
B=2.5;b=B/4
# ================= music =================
# 0-5 darkness
t=tt(6);x=(np.sin(2*np.pi*36.7*t)+.6*np.sin(2*np.pi*36.7*1.007*t)+.5*filt(noise(6),18,70,3)*5)*np.interp(t,[0,1.5,4.6,5,6],[0,.55,1,.5,0]);put(np.tanh(x*.8),0,.40,hall=.15)
voice([(0,62),(1.5,62),(2.0,63),(3.0,63),(3.5,62),(5,61.6)],5.6,('mm','oo'),.25,.62,n=3)
voice([(0,74),(1.1,74),(1.5,75),(2.4,74),(3.2,70)],3.4,('oo','ah'),1.7,.36,n=1,pan=.25,a=.8,r=1.3,hall=1.4,dry=.12)
strings(38,5,.55,0,a=3.4,r=.3,bright=.25);strings(75,3,.10,2.1,a=2.6,r=.2,bright=.6,trem=11);boom(1.15,.42,click=.1);boom(3.1,.32,click=.1);riser(2.2,2.8,.75);rev(5,2,.9)
# 5-12.5 the island
boom(5,1.15);brass(5,[26,38,45,50],5,1.05);metal(5,.7);CH=[(5,5,[38,50,57,62,65]),(10,2.5,[34,46,53,62,65]),(12.5,5,[38,50,57,65,69]),(17.5,2.5,[43,50,58,62,67]),(20,2.5,[34,46,58,62,70]),(22.5,2.5,[33,45,57,61,70])]
for t0,d,c in CH:
    for i,m in enumerate(c):strings(m,d+.8,(.8 if i<2 else .52)*(1 if t0>5 else 1.1),t0-.1,a=.5 if t0>5 else .12,r=.9,bright=.42+.02*(t0-5)*.6,trem=0 if i<3 or t0<12 else 9)
voice([(0,69),(1.6,69),(2,70),(3.2,69),(4,65),(5,65)],5.4,('ah','ah'),5.1,.62,n=8);voice([(0,62),(2.5,62),(5,62)],5.2,('oo','ah'),5.1,.45,n=6);voice([(0,70),(1.2,70),(1.6,69),(2.5,67)],3,('ah','oo'),9.9,.45,n=6)
OST=[0,0,3,0,1,0,7,0];ROOT={5:38,6:38,7:43,8:34,9:33,10:38,11:38}
for bar in range(5,12):
    r=ROOT[bar]+12
    for i in range(16):
        m=r+(OST[i%8] if i%2==0 else 0)+(12 if i%8==6 else 0);g=(.42+.045*(bar-5))*(1 if i%4==0 else .62);spic(m,bar*B+i*b/4,g,-.35,.35+.05*(bar-5))
        if bar>=8 and i%2==0:spic(m+12,bar*B+i*b/4,g*.55,.4,.6)
for bar in range(2,12):
    k=1 if bar>=5 else .55
    for q,g in((0,1),(1.5,.55),(2.5,.7))if bar<8 else((0,1),(.75,.5),(1.5,.7),(2,.6),(2.75,.5),(3,.8),(3.5,.6)):drum(bar*B+q*b,g*k*.62,54 if q in(0,2,3) else 70,(-.3 if q%1 else .15))
rev(12.5,1.6,.8);boom(12.5,1.0);brass(12.5,[26,38,50],3.6,.75);rev(17.5,1.2,.5);boom(17.5,.7);boom(20,.6);boom(22.5,.6);boom(23.75,.5)
# 25-30 the temple: everything tightens, then stops at the door
rev(25,1.7,.9);boom(25,1.05);brass(25,[26,38,45,51],4.6,.9,bend=.6);metal(25,.55,base=277)
for i,m in enumerate([38,50,57,63]):strings(m,5,.7,25,a=.3,r=.25,bright=.62,swell=[.55,.7,.85,1.1,1.35])
strings(74,4.9,.30,25,a=2.5,r=.1,bright=.8,trem=12,swell=[.2,.5,1,1.5]);strings(75,4,.26,26,a=2.5,r=.1,bright=.8,trem=13,swell=[.2,.6,1.5]);voice([(0,62),(2,63),(4.6,65)],4.9,('oo','ah'),25,.6,n=8,r=.3);riser(26.8,3.2,.9)
# 30-47.5 inside: hollow, close, a clock and a few notes
boom(30,.95,d=4.5);metal(30,.5,d=6,base=233)
for t0,d,c,g in((30,7.6,[26,38],.55),(30.5,7,[62,63],.13),(37.5,5.2,[34,46,53],.42),(42.5,5.2,[31,43,50,58],.40),(47.5,5.2,[27,39,46,55],.52),(52.5,5.2,[33,45,52,61],.56)):
    for m in c:strings(m,d,g,t0-.05,a=1.3,r=1.4,bright=.22,trem=8 if m>60 else 0)
MOT=[(30.6,74),(31.85,75),(33.1,74),(34.35,69),(35.6,70),(37.5,74),(38.75,77),(40,75),(41.25,74),(42.5,70),(43.75,74),(45,69),(46.25,67),(47.5,75),(48.75,79),(50,77),(51.25,75)]
for t0,m in MOT:pluck(m,t0,.62,.15*np.sin(t0*3));pluck(m-12,t0+.02,.28,-.2)
for i in range(int(27.5/b)):
    t0=30+i*b;tick(t0,.55 if i%2==0 else .35,.35 if i%2 else -.35,2300 if i%2==0 else 1800)
voice([(0,69),(1.4,70),(2.6,69),(4,65),(5,65)],5.3,('mm','oo'),32.6,.40,n=3);voice([(0,74),(1.6,74),(2.2,77),(3.6,75),(5,74)],5.4,('oo','ah'),37.6,.42,n=2,pan=.2);voice([(0,67),(2.2,70),(4,69)],4.6,('mm','oo'),43,.36,n=4)
for t0,g in((32.5,.55),(36.25,.35),(37.5,.75),(42.5,.55),(45,.4),(46.25,.4),(47.5,.85),(50,.5)):boom(t0,g,click=.2);
rev(37.5,1.3,.45);rev(47.5,1.5,.6)
# 47.5-60 it starts to move again
for bar in range(19,24):
    r={19:39,20:39,21:33,22:33,23:33}[bar]+12;lv=(bar-18)/5
    for i in range(16):
        if bar<21 and i%2:continue
        spic(r+OST[i%8]+(12 if i%8==6 else 0),bar*B+i*b/4,(.25+.42*lv)*(1 if i%4==0 else .6),-.35,.3+.5*lv)
        if bar>=22:spic(r+12+OST[(i+3)%8],bar*B+i*b/4,.3*lv,.4,.8)
    for q in((0,2) if bar<21 else(0,1.5,2,3) if bar<23 else(0,.5,1,1.5,2,2.5,3,3.25,3.5,3.75)):drum(bar*B+q*b,(.3+.45*lv)*(1 if q in(0,2) else .7),56 if q%2==0 else 72,.2*np.sin(q*5))
for t0,g in((52.5,.8),(55,.7),(56.25,.7),(57.5,.95)):boom(t0,g);rev(t0,.9,.35+.3*g)
strings(76,5,.24,55,a=3,r=.1,bright=.9,trem=13,swell=[.2,.6,1.2,1.7]);strings(77,2.6,.26,57.4,a=1.5,r=.08,bright=.9,trem=14,swell=[.4,1.8]);voice([(0,69),(1.2,70),(2.4,73)],2.55,('oo','ah'),57.45,.6,n=8,a=.8,r=.08);riser(56.8,3.15,1.15,8000);brass(57.5,[33,45,52],2.4,.55)
# 60-67.5 the island again
boom(60,1.35,d=4.5);brass(60,[26,38,45,50,57],5.2,1.25);metal(60,.8,d=6)
for t0,d,c in((60,2.6,[38,50,57,62,65,74]),(62.4,3.6,[34,46,53,62,65,70])):
    for i,m in enumerate(c):strings(m,d+.5,.85 if i<2 else .6,t0,a=.1 if t0==60 else .4,r=1.0 if t0==60 else 2.4,bright=.62)
voice([(0,74),(1.8,74),(2.4,75),(3.4,74),(5,69)],5.6,('ah','ah'),60.05,.75,n=9,a=.25,r=2.4);voice([(0,65),(2.4,65),(5,62)],5.4,('ah','oo'),60.05,.55,n=6,a=.25,r=2.2)
for q in(0,1.5,2,3,4,5.5,6,7):drum(60+q*b,.72 if q%4==0 else .5,54 if q%2==0 else 68,.2*np.sin(q*4))
boom(62.5,.95,d=4);boom(65,1.05,(84,27),d=2.5,click=.12);voice([(0,62),(.7,63),(1.5,62),(2.3,61.5)],2.45,('mm','oo'),64.9,.42,n=1,a=.5,r=1.3,hall=1.5,dry=.15);pluck(74,65.0,.4)
# ================= the place itself =================
def amb(t0,d,lo,hi,g,rate=.13,a=.6,r=.6,depth=.6,hall=0):
    t=tt(d);x=np.stack([filt(noise(d),lo,hi,1.2) for _ in(0,1)],1);k=int(d*rate*8)+4;w=np.interp(t,np.linspace(0,d,k),np.convolve(R.random(k+2),[.25,.5,.25],'valid'));put(x*((1-depth)+depth*2*w)[:,None]*env(d,a,r,curve=1)[:,None],t0,g,hall=hall)
def surf(t0,d,g,per=6.2):
    t=tt(d);w=(.5+.5*np.sin(2*np.pi*t/per-1.2))**2.2;x=np.stack([filt(noise(d),90,900,1),filt(noise(d),90,900,1)],1)*(.35+.65*w)[:,None]+np.stack([filt(noise(d),1200,6000,1)]*2,1)*(w**2*.35)[:,None];put(x*env(d,.8,.8,curve=1)[:,None],t0,g)
surf(0,12.8,.050);amb(0,31,160,620,.040,.2);amb(.3,5,300,900,.05,.35,a=2);amb(17,13.2,2200,7500,.012,.5,depth=.9);surf(22,8.5,.022,7);surf(59.8,6.8,.055,7);amb(59.8,7,150,600,.06,.2,r=2)
amb(29.9,30.3,40,240,.055,.1,depth=.2);amb(47.4,7.7,60,140,.03,.1,depth=.1)
def gull(t0,pan,g=1):
    for i in range(3):d=.32;t=tt(d);f=1150+650*np.sin(np.pi*t/d)-250*t/d-60*i;x=sum(np.sin(2*np.pi*q*np.cumsum(f)/SR)/q**1.1 for q in(1,2,3,4))*np.sin(np.pi*t/d)**.7*(1+.4*np.sin(2*np.pi*38*t));put(x,t0+i*.42,.030*g*(1-.22*i),pan,hall=.8,dry=.5)
gull(10.6,-.6);gull(18.6,.6,.6)
def creak(t0,d,g=1,f=(95,60)):
    t=tt(d);u=t/d;rate=np.interp(u,[0,.15,.5,.85,1],[14,34,52,30,9])*(1+.12*np.interp(u,np.linspace(0,1,30),R.standard_normal(30)));ph=np.cumsum(rate)/SR;x=np.zeros(len(t))
    for i in np.where(np.diff(np.floor(ph))>0)[0]:
        n=min(1500,len(t)-i);q=tt(n/SR);x[i:i+n]+=(np.sin(2*np.pi*(430+R.normal(0,25))*q)+.6*np.sin(2*np.pi*(870+R.normal(0,50))*q)+.35*np.sin(2*np.pi*1630*q))[:n]*np.exp(-q*150)[:n]*(.6+.6*R.random())
    put(x*env(d,.08,.3),t0,.085*g,.1,hall=.6,room=.8)
drum(28.0,.35,95,.1,.4);creak(28.05,1.9);creak(30.05,1.8,1.1);amb(30.1,2.6,200,900,.05,.4,a=1.2,r=1.0)
for t0,g in((10,.8),(17.5,.6),(20,.6),(22.5,.6),(23.75,.7),(36.25,.35),(45,.45),(46.25,.45),(55,.6),(56.25,.6)):whoosh(t0,.8,g,(-.7,.7) if int(t0*4)%2 else(.7,-.7))
x=noise(2.6);t=tt(2.6);put(filt(x,55,65)*.4+np.sin(2*np.pi*120*t)*.05+np.sin(2*np.pi*240*t)*.02,57.45,.10*1,hall=.1)
# ================= halls and master =================
def ir(d,dec,lo,hi,pre):
    n=int(d*SR);t=np.arange(n)/SR;x=np.stack([filt(R.standard_normal(n),lo,hi,1)*np.exp(-t*dec) for _ in(0,1)],1);hf=np.stack([filt(R.standard_normal(n),1500,9000,1)*np.exp(-t*dec*2.6) for _ in(0,1)],1);x=x+hf*.5;x*=np.clip(t/.02,0,1)[:,None];x/=np.sqrt((x**2).sum(0));return np.concatenate([np.zeros((int(pre*SR),2)),x])
def conv(x,h):n=2**int(np.ceil(np.log2(len(x)+len(h))));return np.fft.irfft(np.fft.rfft(x,n,axis=0)*np.fft.rfft(h,n,axis=0),n,axis=0)[:len(x)]
mix=BUS['dry']+conv(BUS['hall'],ir(5,1.35,140,5200,.03))*.75+conv(BUS['room'],ir(.7,8,200,5000,.006))*.5
mix=filt(mix,24,17000,2);lowm=filt(mix.mean(1),None,110,2);mix=mix-np.stack([filt(mix[:,i],None,110,2) for i in(0,1)],1)+lowm[:,None]  # bass in the middle
def tilt(x):
    n=2*len(x);F=np.fft.rfft(x,n,axis=0);f=np.fft.rfftfreq(n,1/SR);l=np.log2(np.maximum(f,10));dB=np.interp(l,np.log2([10,40,70,130,300,700,2500,6000,12000]),[-7.5,-7,-5,-2,1,2.5,4,3.5,2]);return np.fft.irfft(F*(10**(dB/20))[:,None],n,axis=0)[:len(x)]
mix=tilt(mix)
# levels ride with the picture, then a slow glue compressor and a soft ceiling
ride=np.interp(np.arange(N)/SR,[0,4.7,5,12.5,25,29.8,30.2,37.5,47.5,52.5,59.6,60,65,67.5],[1.15,1.15,1.05,.95,1,1,1.25,1.25,1.15,1.05,1,1.1,1.1,1]);mix*=ride[:,None]
lv=np.sqrt(np.maximum(filt((mix**2).mean(1),None,3,1),1e-9));mix/=np.percentile(lv,95)*4.6;lv/=np.percentile(lv,95)*4.6;gr=np.minimum(1,(np.maximum(lv,1e-6)/.17)**-.42);mix*=gr[:,None]*1.28
mix*=np.interp(np.arange(N)/SR,[0,.25,66.2,67.45],[0,1,1,0])[:,None]
pk=np.abs(mix).max(1);w=int(.004*SR);from numpy.lib.stride_tricks import sliding_window_view as sv
C=.86;need=np.minimum(1,C/np.maximum(sv(np.pad(pk,(w,w),'edge'),2*w+1).max(1),1e-9));k=np.hanning(2*w+1);k/=k.sum();g=np.convolve(np.pad(need,w,'edge'),k,'valid');mix*=g[:,None];mix=np.clip(mix,-.89,.89)
i=(mix*8388607).astype('<i4').reshape(-1);raw=np.frombuffer(i.tobytes(),np.uint8).reshape(-1,4)[:,:3].tobytes()
with wave.open(sys.argv[1] if len(sys.argv)>1 else 'film/score.wav','wb') as f:f.setnchannels(2);f.setsampwidth(3);f.setframerate(SR);f.writeframes(raw)
for a in np.arange(0,DUR,2.5):s=mix[int(a*SR):int((a+2.5)*SR)];print(f"{a:5.1f}s rms {20*np.log10(np.sqrt((s**2).mean())+1e-9):6.1f} dB  peak {20*np.log10(np.abs(s).max()+1e-9):5.1f}  "+'#'*int(max(0,40+20*np.log10(np.sqrt((s**2).mean())+1e-9))))
